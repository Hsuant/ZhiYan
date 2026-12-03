from fastapi.testclient import TestClient


def test_register_login_logout_and_authenticated_profile(client: TestClient) -> None:
    registration = client.post(
        "/api/v1/auth/register",
        json={
            "email": "reader@example.com",
            "display_name": "阅读者",
            "password": "correct-horse-battery",
        },
    )
    assert registration.status_code == 201
    token = registration.json()["access_token"]

    me = client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert me.status_code == 200
    assert me.json()["display_name"] == "阅读者"

    update = client.patch(
        "/api/v1/auth/me",
        headers={"Authorization": f"Bearer {token}"},
        json={"display_name": "持续学习者"},
    )
    assert update.status_code == 200
    assert update.json()["display_name"] == "持续学习者"

    logout = client.post(
        "/api/v1/auth/logout",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert logout.status_code == 204

    expired = client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert expired.status_code == 401
    assert expired.json()["error"]["code"] == "AUTHENTICATION_REQUIRED"

    login = client.post(
        "/api/v1/auth/login",
        json={"email": "reader@example.com", "password": "correct-horse-battery"},
    )
    assert login.status_code == 200


def test_duplicate_registration_is_rejected(client: TestClient) -> None:
    payload = {
        "email": "duplicate@example.com",
        "display_name": "重复用户",
        "password": "correct-horse-battery",
    }
    assert client.post("/api/v1/auth/register", json=payload).status_code == 201
    duplicate = client.post("/api/v1/auth/register", json=payload)

    assert duplicate.status_code == 409
    assert duplicate.json()["error"]["code"] == "CONFLICT"


def test_account_deletion_removes_access(client: TestClient) -> None:
    registration = client.post(
        "/api/v1/auth/register",
        json={
            "email": "delete-me@example.com",
            "display_name": "待注销用户",
            "password": "correct-horse-battery",
        },
    )
    token = registration.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    deleted = client.delete("/api/v1/auth/me", headers=headers)
    assert deleted.status_code == 204

    assert client.get("/api/v1/auth/me", headers=headers).status_code == 401
    login = client.post(
        "/api/v1/auth/login",
        json={"email": "delete-me@example.com", "password": "correct-horse-battery"},
    )
    assert login.status_code == 401


def test_malformed_authorization_returns_safe_unauthorized_error(client: TestClient) -> None:
    response = client.get(
        "/api/v1/auth/me",
        headers={"Authorization": "Basic invalid"},
    )

    assert response.status_code == 401
    assert response.json()["error"]["code"] == "AUTHENTICATION_REQUIRED"
