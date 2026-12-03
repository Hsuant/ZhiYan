from collections.abc import Iterator
from pathlib import Path
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient

from zhiyan.bootstrap.app_factory import create_app
from zhiyan.core.config import Environment, Settings
from zhiyan.infrastructure.database import Database


@pytest.fixture
def database(tmp_path: Path) -> Iterator[Database]:
    db = Database(f"sqlite+pysqlite:///{(tmp_path / 'zhiyan-test.db').as_posix()}")
    db.create_schema()
    yield db
    db.drop_schema()
    db.engine.dispose()


@pytest.fixture
def client(database: Database) -> Iterator[TestClient]:
    settings = Settings(_env_file=None, environment=Environment.TEST)
    with TestClient(create_app(settings=settings, database=database)) as test_client:
        yield test_client


@pytest.fixture
def register_user(client: TestClient):
    def register(
        email: str | None = None,
        *,
        password: str = "correct-horse-battery",
        display_name: str = "学习者",
    ) -> tuple[dict[str, object], dict[str, str]]:
        normalized_email = email or f"learner-{uuid4().hex[:8]}@example.com"
        response = client.post(
            "/api/v1/auth/register",
            json={
                "email": normalized_email,
                "display_name": display_name,
                "password": password,
            },
        )
        assert response.status_code == 201, response.text
        payload = response.json()
        token = str(payload["access_token"])
        return payload, {"Authorization": f"Bearer {token}"}

    return register
