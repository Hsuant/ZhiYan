from collections.abc import Callable
from datetime import date, timedelta
from uuid import UUID, uuid4

from fastapi.testclient import TestClient
from sqlalchemy import select

from zhiyan.infrastructure.database import Database
from zhiyan.infrastructure.tables import DomainEventRow


def _create_active_plan(
    client: TestClient,
    headers: dict[str, str],
) -> dict[str, object]:
    response = client.post(
        "/api/v1/learning-plans",
        headers={**headers, "Idempotency-Key": f"phase3-{uuid4()}"},
        json={
            "topic": "Python",
            "goal_statement": "三个月内能够独立完成一个小型后端项目",
            "current_level": "beginner",
            "weekly_minutes": 480,
            "target_date": (date.today() + timedelta(days=90)).isoformat(),
            "preference": "practice",
            "notes": "",
        },
    )
    assert response.status_code == 201, response.text
    plan = response.json()
    confirmed = client.post(
        f"/api/v1/learning-plans/{plan['id']}/confirm",
        headers=headers,
    )
    assert confirmed.status_code == 200
    return confirmed.json()


def test_phase3_learning_notes_analytics_and_recommendations(
    client: TestClient,
    register_user: Callable[..., tuple[dict[str, object], dict[str, str]]],
) -> None:
    _, headers = register_user()
    plan = _create_active_plan(client, headers)
    plan_id = plan["id"]
    task = plan["current_path"]["stages"][0]["tasks"][0]

    paused = client.post(f"/api/v1/learning-plans/{plan_id}/pause", headers=headers)
    assert paused.status_code == 200
    assert paused.json()["status"] == "paused"
    resumed = client.post(f"/api/v1/learning-plans/{plan_id}/resume", headers=headers)
    assert resumed.status_code == 200
    assert resumed.json()["status"] == "active"

    adjusted = client.post(
        f"/api/v1/learning-plans/{plan_id}/adjustments/schedule",
        headers=headers,
        json={
            "expected_version": 1,
            "weekly_minutes": 240,
            "target_date": (date.today() + timedelta(days=120)).isoformat(),
            "reason": "学习时间调整为每周四小时",
            "trim_optional": True,
        },
    )
    assert adjusted.status_code == 200, adjusted.text
    assert adjusted.json()["current_path"]["version_number"] == 2
    assert adjusted.json()["goal"]["weekly_minutes"] == 240
    plan = adjusted.json()
    task = plan["current_path"]["stages"][0]["tasks"][0]

    noted = client.patch(
        f"/api/v1/learning-plans/{plan_id}/tasks/{task['id']}/notes",
        headers=headers,
        json={"notes": "记录一个仍需验证的问题"},
    )
    assert noted.status_code == 200
    assert noted.json()["current_path"]["stages"][0]["tasks"][0]["notes"].startswith("记录")

    started = client.post(
        f"/api/v1/learning-plans/{plan_id}/tasks/{task['id']}/start",
        headers=headers,
    )
    assert started.status_code == 200
    completed = client.post(
        f"/api/v1/learning-plans/{plan_id}/tasks/{task['id']}/complete",
        headers=headers,
        json={"note": "完成", "actual_minutes": 35},
    )
    assert completed.status_code == 200

    analytics = client.get("/api/v1/analytics?days=14", headers=headers)
    assert analytics.status_code == 200
    assert analytics.json()["recorded_minutes"] == 35
    assert analytics.json()["completed_tasks"] == 1

    recommendations = client.get(
        f"/api/v1/learning-plans/{plan_id}/recommendations",
        headers=headers,
    )
    assert recommendations.status_code == 200, recommendations.text
    recommendation = recommendations.json()[0]
    assert recommendation["basis"]
    first_stage_task_ids = {item["id"] for item in plan["current_path"]["stages"][0]["tasks"]}
    assert recommendation["task_id"] in first_stage_task_ids
    assert all(item["task_id"] in first_stage_task_ids for item in recommendations.json())
    accepted = client.post(
        f"/api/v1/learning-plans/recommendations/{recommendation['id']}/accept",
        headers=headers,
    )
    assert accepted.status_code == 200
    assert accepted.json()["status"] == "accepted"


def test_phase3_ai_knowledge_and_resources_are_owner_scoped(
    client: TestClient,
    register_user: Callable[..., tuple[dict[str, object], dict[str, str]]],
) -> None:
    _, owner_headers = register_user()
    _, other_headers = register_user()

    goal = client.post(
        "/api/v1/ai/goals/analyze",
        headers={**owner_headers, "Idempotency-Key": "goal-1"},
        json={"text": "我想用三个月学习 Python，零基础，每周 6 小时"},
    )
    assert goal.status_code == 200, goal.text
    assert goal.json()["result"]["current_level"] == "beginner"
    assert goal.json()["result"]["weekly_minutes"] == 360
    replay = client.post(
        "/api/v1/ai/goals/analyze",
        headers={**owner_headers, "Idempotency-Key": "goal-1"},
        json={"text": "我想用三个月学习 Python，零基础，每周 6 小时"},
    )
    assert replay.status_code == 200
    assert replay.json()["replayed"] is True

    draft = client.post(
        "/api/v1/ai/paths/draft",
        headers={**owner_headers, "Idempotency-Key": "draft-1"},
        json={
            "topic": "Python",
            "goal_statement": "能够完成一个后端项目",
            "current_level": "beginner",
            "weekly_minutes": 360,
            "target_date": (date.today() + timedelta(days=90)).isoformat(),
        },
    )
    assert draft.status_code == 200, draft.text
    assert draft.json()["result"]["stages"]

    graph = client.get("/api/v1/knowledge/graph?topic=Python", headers=owner_headers)
    assert graph.status_code == 200
    assert len(graph.json()["nodes"]) >= 5

    plan = _create_active_plan(client, owner_headers)
    task = plan["current_path"]["stages"][0]["tasks"][0]
    resource = client.post(
        "/api/v1/resources",
        headers=owner_headers,
        json={
            "title": "Python 官方教程",
            "description": "用户提供的学习资源",
            "resource_type": "document",
            "url": "https://docs.python.org/3/tutorial/",
            "source_name": "Python",
            "language": "zh-CN",
            "difficulty": "beginner",
            "knowledge_keys": ["python:environment"],
        },
    )
    assert resource.status_code == 201, resource.text
    resource_id = resource.json()["id"]
    attached = client.post(
        f"/api/v1/resources/{resource_id}/tasks/{plan['id']}/{task['id']}",
        headers=owner_headers,
    )
    assert attached.status_code == 204
    listed = client.get(
        f"/api/v1/resources/tasks/{plan['id']}/{task['id']}",
        headers=owner_headers,
    )
    assert listed.status_code == 200
    assert listed.json()[0]["title"] == "Python 官方教程"

    denied = client.get(
        f"/api/v1/resources/tasks/{plan['id']}/{task['id']}",
        headers=other_headers,
    )
    assert denied.status_code == 404
    exposed = client.get("/api/v1/resources", headers=other_headers)
    assert exposed.status_code == 200
    assert exposed.json() == []


def test_learning_actions_write_transactional_domain_events(
    client: TestClient,
    database: Database,
    register_user: Callable[..., tuple[dict[str, object], dict[str, str]]],
) -> None:
    _, headers = register_user()
    plan = _create_active_plan(client, headers)

    with database.session() as session:
        event_types = set(
            session.scalars(
                select(DomainEventRow.event_type).where(
                    DomainEventRow.aggregate_id == UUID(str(plan["id"])),
                )
            ).all()
        )

    assert {
        "LearningGoalCreated",
        "LearningPathGenerated",
        "LearningPathConfirmed",
    }.issubset(event_types)
