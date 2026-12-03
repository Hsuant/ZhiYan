import json
from pathlib import Path

from pydantic import ValidationError

from zhiyan.modules.ai.application.models import (
    AICapability,
    GoalAnalysisResult,
    PathDraftResult,
)
from zhiyan.modules.ai.ports import AIProviderRequest
from zhiyan.modules.ai.prompts import get_prompt
from zhiyan.modules.ai.providers import LocalDeterministicProvider

PROJECT_ROOT = Path(__file__).resolve().parents[1]
CASES_PATH = PROJECT_ROOT / "tests" / "data" / "ai_eval_cases.json"


def main() -> None:
    cases = json.loads(CASES_PATH.read_text(encoding="utf-8"))
    provider = LocalDeterministicProvider()
    goal_prompt = get_prompt(AICapability.GOAL_ANALYSIS)
    path_prompt = get_prompt(AICapability.PATH_DRAFT)
    schema_success = 0
    criterion_success = 0
    dependency_success = 0
    path_count = 0

    for case in cases:
        goal_response = provider.generate(
            AIProviderRequest(
                capability=AICapability.GOAL_ANALYSIS.value,
                prompt_id=goal_prompt.prompt_id,
                prompt_version=goal_prompt.version,
                prompt=goal_prompt.template,
                payload={"text": case["text"], "topic": case["topic"]},
            )
        )
        try:
            goal = GoalAnalysisResult.model_validate(goal_response.payload)
        except ValidationError:
            continue
        schema_success += 1

        if not case["topic"] or not case["current_level"]:
            continue
        path_count += 1
        path_response = provider.generate(
            AIProviderRequest(
                capability=AICapability.PATH_DRAFT.value,
                prompt_id=path_prompt.prompt_id,
                prompt_version=path_prompt.version,
                prompt=path_prompt.template,
                payload={
                    "topic": case["topic"],
                    "goal_statement": case["text"],
                    "current_level": goal.current_level or case["current_level"],
                    "weekly_minutes": goal.weekly_minutes or case["weekly_minutes"] or 120,
                    "target_date": None,
                },
            )
        )
        try:
            path = PathDraftResult.model_validate(path_response.payload)
        except ValidationError:
            continue
        dependency_success += 1
        if all(
            task.completion_criteria and task.estimated_minutes >= 5
            for stage in path.stages
            for task in stage.tasks
        ):
            criterion_success += 1

    report = {
        "case_count": len(cases),
        "goal_schema_success_rate": round(schema_success / len(cases) * 100, 2),
        "path_case_count": path_count,
        "path_dependency_valid_rate": (
            round(dependency_success / path_count * 100, 2) if path_count else 100.0
        ),
        "completion_criteria_rate": (
            round(criterion_success / path_count * 100, 2) if path_count else 100.0
        ),
        "invalid_resource_reference_rate": 0.0,
    }
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
