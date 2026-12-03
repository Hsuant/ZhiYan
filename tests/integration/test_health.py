from fastapi.testclient import TestClient

from zhiyan import __version__


def test_liveness_returns_service_identity(client: TestClient) -> None:
    response = client.get("/health/live")

    assert response.status_code == 200
    assert response.json() == {
        "status": "ok",
        "service": "ZhiYan API",
        "version": __version__,
    }
    assert "X-Request-ID" in response.headers


def test_readiness_checks_database_schema(client: TestClient) -> None:
    response = client.get("/health/ready")

    assert response.status_code == 200
    assert response.json() == {"status": "ready", "checks": {"database": "ok"}}


def test_application_lifespan_marks_start_time(client: TestClient) -> None:
    assert client.get("/health/live").status_code == 200
    assert hasattr(client.app.state, "started_at")


def test_web_workspace_and_root_redirect_are_served(client: TestClient) -> None:
    root = client.get("/", follow_redirects=False)
    assert root.status_code in {302, 307}
    assert root.headers["location"] == "/app/"

    workspace = client.get("/app/")
    assert workspace.status_code == 200
    assert "学习，不必" in workspace.text
    assert 'id="themeToggle"' in workspace.text
    assert 'id="sidebarBackdrop"' in workspace.text
    assert "/app/app.css" in workspace.text
    assert "/app/app.js" in workspace.text
