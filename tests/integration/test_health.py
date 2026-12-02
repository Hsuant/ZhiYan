from fastapi.testclient import TestClient

from zhiyan.bootstrap.app_factory import create_app
from zhiyan.core.config import Settings


def make_client(**settings_overrides: object) -> TestClient:
    settings = Settings(_env_file=None, **settings_overrides)
    return TestClient(create_app(settings))


def test_liveness_returns_service_identity() -> None:
    with make_client() as client:
        response = client.get("/health/live")

    assert response.status_code == 200
    assert response.json() == {
        "status": "ok",
        "service": "ZhiYan API",
        "version": "0.1.0",
    }
    assert "X-Request-ID" in response.headers


def test_readiness_has_no_external_dependency() -> None:
    with make_client() as client:
        response = client.get("/health/ready")

    assert response.status_code == 200
    assert response.json() == {"status": "ready", "checks": {}}


def test_application_lifespan_marks_start_time() -> None:
    app = create_app(Settings(_env_file=None))

    with TestClient(app) as client:
        assert client.get("/health/live").status_code == 200
        assert hasattr(app.state, "started_at")
