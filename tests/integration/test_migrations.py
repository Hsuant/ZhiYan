from pathlib import Path

from alembic import command
from alembic.config import Config
from sqlalchemy import inspect

from zhiyan.infrastructure.database import Database

PROJECT_ROOT = Path(__file__).resolve().parents[2]


def test_migration_builds_and_removes_complete_schema(
    tmp_path: Path,
    monkeypatch,
) -> None:
    database_url = f"sqlite+pysqlite:///{(tmp_path / 'migration.db').as_posix()}"
    monkeypatch.setenv("ZHIYAN_DATABASE_URL", database_url)
    config = Config(str(PROJECT_ROOT / "alembic.ini"))
    config.set_main_option("script_location", str(PROJECT_ROOT / "migrations"))

    command.upgrade(config, "head")

    database = Database(database_url)
    assert database.check_schema()
    tables = set(inspect(database.engine).get_table_names())
    assert "learning_plans" in tables
    assert "assessments" in tables

    command.downgrade(config, "base")
    assert "users" not in inspect(database.engine).get_table_names()
    database.engine.dispose()
