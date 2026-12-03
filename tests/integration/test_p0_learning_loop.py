from collections.abc import Callable
from datetime import date, timedelta

from fastapi.testclient import TestClient


def _create_plan(
    client: TestClient,
    headers: dict[str, str],
    *,
    idempotency_key: str = "python-plan-001",
) -> dict[str, object]:
    response = client.post(
        "/api/v1/learning-plans",
        headers={**headers, "Idempotency-Key": idempotency_key},
        json={
            "topic": "Python",
            "goal_statement": "三个月内能够独立完成一个小型后端项目",
            "current_level": "beginner",
            "weekly_minutes": 480,
            "target_date": (date.today() + timedelta(days=90)).isoformat(),
            "preference": "practice",
            "notes": "每天可以安排一小时",
        },
    )
    assert response.status_code in {200, 201}, response.text
    return response.json()


def test_complete_p0_learning_loop_with_versioned_adjustment(
    client: TestClient,
    register_user: Callable[..., tuple[dict[str, object], dict[str, str]]],
) -> None:
    _, headers = register_user()
    draft = _create_plan(client, headers)
    plan_id = draft["id"]
    first_stage = draft["current_path"]["stages"][0]

    confirmed = client.post(f"/api/v1/learning-plans/{plan_id}/confirm", headers=headers)
    assert confirmed.status_code == 200
    assert confirmed.json()["status"] == "active"

    for task in first_stage["tasks"]:
        started = client.post(
            f"/api/v1/learning-plans/{plan_id}/tasks/{task['id']}/start",
            headers=headers,
        )
        assert started.status_code == 200
        completed = client.post(
            f"/api/v1/learning-plans/{plan_id}/tasks/{task['id']}/complete",
            headers=headers,
            json={"note": "完成练习并记录问题"},
        )
        assert completed.status_code == 200

    awaiting = client.get(f"/api/v1/learning-plans/{plan_id}", headers=headers)
    assert awaiting.json()["current_path"]["stages"][0]["status"] == "awaiting_assessment"

    assessment = client.post(
        f"/api/v1/learning-plans/{plan_id}/stages/{first_stage['id']}/assessments",
        headers=headers,
        json={"result": "not_mastered", "evidence": "函数和异常处理仍需加强"},
    )
    assert assessment.status_code == 200, assessment.text
    suggestion = assessment.json()["adjustments"][0]
    assert suggestion["status"] == "suggested"
    assert "专项复习" in suggestion["title"]

    applied = client.post(
        f"/api/v1/learning-plans/{plan_id}/adjustments/{suggestion['id']}/apply",
        headers=headers,
    )
    assert applied.status_code == 200, applied.text
    updated = applied.json()
    assert updated["current_path"]["version_number"] == 2
    assert updated["current_path"]["stages"][0]["tasks"][0]["status"] == "not_started"
    assert len(updated["version_history"]) == 2

    persisted = client.get(f"/api/v1/learning-plans/{plan_id}", headers=headers)
    assert persisted.status_code == 200
    assert persisted.json()["current_path"]["version_number"] == 2


def test_idempotent_create_returns_same_plan(
    client: TestClient,
    register_user: Callable[..., tuple[dict[str, object], dict[str, str]]],
) -> None:
    _, headers = register_user()
    first = _create_plan(client, headers, idempotency_key="same-request")
    second = _create_plan(client, headers, idempotency_key="same-request")

    assert first["id"] == second["id"]


def test_cross_user_access_is_denied_without_resource_leak(
    client: TestClient,
    register_user: Callable[..., tuple[dict[str, object], dict[str, str]]],
) -> None:
    _, owner_headers = register_user()
    _, other_headers = register_user()
    plan = _create_plan(client, owner_headers)

    response = client.get(
        f"/api/v1/learning-plans/{plan['id']}",
        headers=other_headers,
    )
    assert response.status_code == 404
    assert response.json()["error"]["message"] == "学习计划不存在"

    task_id = plan["current_path"]["stages"][0]["tasks"][0]["id"]
    mutate = client.post(
        f"/api/v1/learning-plans/{plan['id']}/tasks/{task_id}/start",
        headers=other_headers,
    )
    assert mutate.status_code == 404
