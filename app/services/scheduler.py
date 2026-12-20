"""Background scheduler wrapper around APScheduler's AsyncIOScheduler.

Phase 1 only sets up the scheduler object and lifecycle. Phase 2 registers the
war-detection job; Phase 5 registers the roster / stats / status refresh jobs.
Keeping registration out of this module means the scheduler has no knowledge of
war logic — callers pass in coroutines.
"""

from __future__ import annotations

import asyncio
import os
import sys
from collections.abc import Callable, Coroutine
from datetime import UTC
from typing import Any

from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.interval import IntervalTrigger

from app.utils.logging import get_logger

logger = get_logger(__name__)

# A job is any zero-arg coroutine function. Its return value (if any) is ignored.
AsyncJob = Callable[[], Coroutine[Any, Any, Any]]

# Healthy runs take seconds, but a war-time refresh can wait on API rate limits, so
# the limit is generous: restarting a slow bot mid-war would be worse than waiting.
# With max_instances=1 one run that never ends blocks its job for good, as happened
# from 10 to 19 Dec 2026.
MAX_JOB_RUNTIME_SECONDS = 1800.0


def _restart_process(job_id: str) -> None:
    """Exit hard so Docker's restart policy starts a clean bot.

    Cancelling is not enough: a database call on a dead link also waits forever
    while cleaning up, and so would an orderly shutdown.
    """
    sys.stdout.flush()
    sys.stderr.flush()
    os._exit(1)


class Scheduler:
    def __init__(self, *, on_stuck: Callable[[str], None] = _restart_process) -> None:
        self._on_stuck = on_stuck
        # coalesce: if the loop was blocked, run a missed job once, not N times.
        # max_instances=1: never run two copies of the same job concurrently.
        self._scheduler = AsyncIOScheduler(
            job_defaults={"coalesce": True, "max_instances": 1, "misfire_grace_time": 30}
        )

    def add_interval_job(
        self,
        func: AsyncJob,
        *,
        seconds: int,
        job_id: str,
        start_immediately: bool = True,
        max_runtime: float = MAX_JOB_RUNTIME_SECONDS,
    ) -> None:
        trigger = IntervalTrigger(seconds=seconds)
        self._scheduler.add_job(
            self._watched(func, job_id=job_id, max_runtime=max_runtime),
            trigger=trigger,
            id=job_id,
            name=job_id,  # otherwise every job is logged under the wrapper's name
            replace_existing=True,
            next_run_time=None if not start_immediately else _now(),
        )
        logger.info("scheduler.job_added", job_id=job_id, interval_seconds=seconds)

    def _watched(self, func: AsyncJob, *, job_id: str, max_runtime: float) -> AsyncJob:
        async def run() -> None:
            task = asyncio.ensure_future(func())
            done, _ = await asyncio.wait({task}, timeout=max_runtime)
            if done:
                task.result()  # re-raise, so APScheduler still logs failures
                return
            logger.error(
                "scheduler.job_stuck", job_id=job_id, max_runtime_seconds=max_runtime
            )
            self._on_stuck(job_id)

        return run

    def reschedule(self, job_id: str, *, seconds: int) -> None:
        """Change an existing job's interval (used to switch war-check cadence)."""
        self._scheduler.reschedule_job(job_id, trigger=IntervalTrigger(seconds=seconds))
        logger.info("scheduler.job_rescheduled", job_id=job_id, interval_seconds=seconds)

    def start(self) -> None:
        self._scheduler.start()
        logger.info("scheduler.started")

    def shutdown(self) -> None:
        if self._scheduler.running:
            self._scheduler.shutdown(wait=False)
            logger.info("scheduler.stopped")


def _now() -> Any:
    from datetime import datetime

    return datetime.now(tz=UTC)
