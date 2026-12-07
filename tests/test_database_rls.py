"""``create_all`` locks every table on Postgres so Supabase's Data API roles can't use them."""

from __future__ import annotations

from types import SimpleNamespace

from app.database.database import Database, _enable_row_level_security
from app.database.models import Base


class _FakePostgresConn:
    """Records the SQL it is given; quotes like Postgres does."""

    def __init__(self) -> None:
        self.dialect = SimpleNamespace(name="postgresql", identifier_preparer=SimpleNamespace(quote=lambda n: f'"{n}"'))
        self.statements: list[str] = []

    def execute(self, statement: object) -> None:
        self.statements.append(str(statement))


def test_every_model_table_gets_row_level_security_on_postgres() -> None:
    conn = _FakePostgresConn()
    locked = _enable_row_level_security(conn)  # type: ignore[arg-type]

    tables = {t.name for t in Base.metadata.sorted_tables}
    assert set(locked) == tables
    assert "guild_configs" in locked  # holds other factions' (encrypted) API keys
    for name in tables:
        assert f'ALTER TABLE "{name}" ENABLE ROW LEVEL SECURITY' in conn.statements


def test_sqlite_is_left_alone() -> None:
    conn = _FakePostgresConn()
    conn.dialect.name = "sqlite"
    assert _enable_row_level_security(conn) == []  # type: ignore[arg-type]
    assert conn.statements == []


async def test_create_all_still_works_on_sqlite(database: Database) -> None:
    await database.create_all()
    await database.create_all()
