from fastapi.testclient import TestClient

from zhiyan.bootstrap.app_factory import create_app
from zhiyan.core.config import Settings
from zhiyan.infrastructure.database import Database


def test_404_uses_stable_error_envelope(client: TestClient) -> None:
    response = client.get("/missing", headers={"X-Request-ID": "client-request-123"})

    assert response.status_code == 404
    assert response.headers["X-Request-ID"] == "client-request-123"
    body = response.json()
    assert body["error"]["code"] == "NOT_FOUND"
    assert body["error"]["message"] == "The requested resource was not found"
    assert body["error"]["request_id"] == "client-request-123"


def test_invalid_supplied_request_id_is_replaced(client: TestClient) -> None:
    response = client.get("/health/live", headers={"X-Request-ID": "contains spaces"})

    request_id = response.headers["X-Request-ID"]
    assert request_id != "contains spaces"
    assert len(request_id) == 32


def test_docs_can_be_disabled(database: Database) -> None:
    with TestClient(
        create_app(
            settings=Settings(_env_file=None, docs_enabled=False),
            database=database,
        )
    ) as client:
        docs_response = client.get("/docs")
        schema_response = client.get("/openapi.json")

    assert docs_response.status_code == 404
    assert schema_response.status_code == 404
