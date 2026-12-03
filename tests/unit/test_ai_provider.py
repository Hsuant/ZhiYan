import json
from pathlib import Path

from zhiyan.modules.ai.application.models import (
    AICapability,
    GoalAnalysisResult,
    PathDraftResult,
)
from zhiyan.modules.ai.ports import AIProviderRequest
from zhiyan.modules.ai.prompts import get_prompt
from zhiyan.modules.ai.providers import LocalDeterministicProvider

PROJECT_ROOT = Path(__file__).resolve().parents[2]


def test_local_provider_outputs_validate_for_evaluation_cases() -> None:
    cases = json.loads(
        (PROJECT_ROOT / "tests" / "data" / "ai_eval_cases.json").read_text(encoding="utf-8")
    )
    provider = LocalDeterministicProvider()
    goal_prompt = get_prompt(AICapability.GOAL_ANALYSIS)
    path_prompt = get_prompt(AICapability.PATH_DRAFT)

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
        goal = GoalAnalysisResult.model_validate(goal_response.payload)
        assert goal.goal_statement == case["text"]

        if case["topic"] and case["current_level"]:
            path_response = provider.generate(
                AIProviderRequest(
                    capability=AICapability.PATH_DRAFT.value,
                    prompt_id=path_prompt.prompt_id,
                    prompt_version=path_prompt.version,
                    prompt=path_prompt.template,
                    payload={
                        "topic": case["topic"],
                        "goal_statement": case["text"],
                        "current_level": case["current_level"],
                        "weekly_minutes": case["weekly_minutes"] or 120,
                        "target_date": None,
                    },
                )
            )
            path = PathDraftResult.model_validate(path_response.payload)
            assert path.stages
            assert all(task.completion_criteria for stage in path.stages for task in stage.tasks)
