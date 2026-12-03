from enum import StrEnum


class LearningLevel(StrEnum):
    BEGINNER = "beginner"
    ELEMENTARY = "elementary"
    INTERMEDIATE = "intermediate"
    ADVANCED = "advanced"


class LearningPreference(StrEnum):
    READING = "reading"
    PRACTICE = "practice"
    VIDEO = "video"
    MIXED = "mixed"


class PlanStatus(StrEnum):
    DRAFT = "draft"
    ACTIVE = "active"
    PAUSED = "paused"
    COMPLETED = "completed"
    ARCHIVED = "archived"


class StageStatus(StrEnum):
    LOCKED = "locked"
    AVAILABLE = "available"
    IN_PROGRESS = "in_progress"
    AWAITING_ASSESSMENT = "awaiting_assessment"
    COMPLETED = "completed"


class TaskStatus(StrEnum):
    NOT_STARTED = "not_started"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"


class AssessmentResult(StrEnum):
    MASTERED = "mastered"
    PARTIAL = "partial"
    NOT_MASTERED = "not_mastered"


class AdjustmentStatus(StrEnum):
    SUGGESTED = "suggested"
    APPLIED = "applied"
    DISMISSED = "dismissed"


class AdjustmentAction(StrEnum):
    REVIEW = "review"
    PRACTICE = "practice"
    CONTINUE = "continue"
