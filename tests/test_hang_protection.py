"""Nothing may wait forever: a stuck wait froze every scheduled job from 10 to 19 Dec 2026."""

from __future__ import annotations

import asyncio
from typing import Any

from app.config.settings import Settings
from app.database import database as database_module
from app.services.scheduler import Scheduler


async def test_a_job_that_will_not_stop_is_reported() -> None:
    reported: list[str] = []
    seen = asyncio.Event()
    release = asyncio.Event()

    async def job() -> None:
        # Like the database driver on a dead link: cancelling it is not enough,
        # because its clean-up waits for a reply that never arrives.
        try:
            await release.wait()
        finally:
            await release.wait()

    def on_stuck(job_id: str) -> None:
        reported.append(job_id)
        seen.set()

    scheduler = Scheduler(on_stuck=on_stuck)
    scheduler.add_interval_job(job, seconds=60, job_id="stuck", max_runtime=0.2)
    scheduler.start()
    try:
        await asyncio.wait_for(seen.wait(), timeout=4)
    finally:
        release.set()
        scheduler.shutdown()

    assert reported == ["stuck"]


async def test_a_healthy_job_is_not_reported() -> None:
    reported: list[str] = []
    ran = asyncio.Event()

    async def job() -> None:
        ran.set()

    scheduler = Scheduler(on_stuck=reported.append)
    scheduler.add_interval_job(job, seconds=60, job_id="fine", max_runtime=0.2)
    scheduler.start()
    try:
        await asyncio.wait_for(ran.wait(), timeout=4)
        await asyncio.sleep(0.4)  # well past max_runtime
        # The logs must still say which job is which.
        assert scheduler._scheduler.get_job("fine").name == "fine"
    finally:
        scheduler.shutdown()

    assert reported == []


def _engine_kwargs(monkeypatch: Any, url: str) -> dict[str, Any]:
    seen: dict[str, Any] = {}

    def fake_engine(_url: str, **kwargs: Any) -> object:
        seen.update(kwargs)
        return object()

    monkeypatch.setattr(database_module, "create_async_engine", fake_engine)
    monkeypatch.setattr(database_module, "async_sessionmaker", lambda *a, **k: None)
    database_module.Database(Settings(_env_file=None, database_url=url))
    return seen


def test_postgres_queries_have_a_time_limit(monkeypatch: Any) -> None:
    kwargs = _engine_kwargs(monkeypatch, "postgresql+asyncpg://u:p@localhost/x")
    assert kwargs["connect_args"] == {"command_timeout": 60}


def test_sqlite_gets_no_postgres_options(monkeypatch: Any) -> None:
    kwargs = _engine_kwargs(monkeypatch, "sqlite+aiosqlite:///:memory:")
    assert "connect_args" not in kwargs
