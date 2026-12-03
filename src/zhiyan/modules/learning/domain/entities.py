from dataclasses import dataclass, field
from datetime import date, datetime
from uuid import UUID, uuid4

from zhiyan.modules.learning.domain.enums import (
    AdjustmentAction,
    AdjustmentStatus,
    AssessmentResult,
    LearningLevel,
    LearningPreference,
    PlanStatus,
    StageStatus,
    TaskStatus,
)


class LearningDomainError(ValueError):
    pass


@dataclass(frozen=True)
class LearningGoal:
    topic: str
    goal_statement: str
    current_level: LearningLevel
    weekly_minutes: int
    target_date: date | None = None
    preference: LearningPreference = LearningPreference.MIXED
    notes: str = ""

    def __post_init__(self) -> None:
        topic = self.topic.strip()
        statement = self.goal_statement.strip()
        if not 2 <= len(topic) <= 120:
            raise LearningDomainError("学习主题长度必须为 2 到 120 个字符")
        if not 10 <= len(statement) <= 2000:
            raise LearningDomainError("请提供更具体的学习目标，至少 10 个字符")
        if not 30 <= self.weekly_minutes <= 10080:
            raise LearningDomainError("每周学习时间必须在 30 到 10080 分钟之间")
        if len(self.notes.strip()) > 4000:
            raise LearningDomainError("补充说明不能超过 4000 个字符")
        object.__setattr__(self, "topic", topic)
        object.__setattr__(self, "goal_statement", statement)
        object.__setattr__(self, "notes", self.notes.strip())


@dataclass
class LearningTask:
    id: UUID
    title: str
    description: str
    objective: str
    estimated_minutes: int
    completion_criteria: str
    position: int
    status: TaskStatus = TaskStatus.NOT_STARTED
    started_at: datetime | None = None
    completed_at: datetime | None = None
    notes: str = ""
    knowledge_keys: list[str] = field(default_factory=list)
    depends_on_task_ids: list[UUID] = field(default_factory=list)
    is_optional: bool = False

    def start(self, now: datetime) -> None:
        if self.status is not TaskStatus.NOT_STARTED:
            raise LearningDomainError("只有未开始的任务可以开始")
        self.status = TaskStatus.IN_PROGRESS
        self.started_at = now

    def complete(self, now: datetime) -> None:
        if self.status is not TaskStatus.IN_PROGRESS:
            raise LearningDomainError("只有进行中的任务可以完成")
        self.status = TaskStatus.COMPLETED
        self.completed_at = now


@dataclass
class LearningStage:
    id: UUID
    title: str
    objective: str
    position: int
    tasks: list[LearningTask]
    status: StageStatus = StageStatus.LOCKED

    @property
    def all_tasks_completed(self) -> bool:
        return bool(self.tasks) and all(task.status is TaskStatus.COMPLETED for task in self.tasks)


@dataclass
class ProgressRecord:
    id: UUID
    task_id: UUID
    from_status: TaskStatus
    to_status: TaskStatus
    note: str
    created_at: datetime
    actual_minutes: int | None = None


@dataclass
class PathVersion:
    id: UUID
    version_number: int
    change_reason: str
    stages: list[LearningStage]
    created_at: datetime

    @property
    def estimated_minutes(self) -> int:
        return sum(task.estimated_minutes for stage in self.stages for task in stage.tasks)


@dataclass
class Assessment:
    id: UUID
    stage_id: UUID
    path_version_id: UUID
    result: AssessmentResult
    evidence: str
    created_at: datetime


@dataclass
class AdjustmentSuggestion:
    id: UUID
    assessment_id: UUID
    source_version: int
    action: AdjustmentAction
    title: str
    rationale: str
    status: AdjustmentStatus
    created_at: datetime
    applied_at: datetime | None = None


@dataclass
class LearningPlan:
    id: UUID
    owner_user_id: UUID
    title: str
    goal: LearningGoal
    idempotency_key: str
    status: PlanStatus
    versions: list[PathVersion]
    progress_records: list[ProgressRecord]
    assessments: list[Assessment]
    adjustments: list[AdjustmentSuggestion]
    created_at: datetime
    updated_at: datetime
    confirmed_at: datetime | None = None
    warnings: list[str] = field(default_factory=list)
    generation_provider: str = "rules"

    @classmethod
    def create_draft(
        cls,
        *,
        plan_id: UUID,
        owner_user_id: UUID,
        title: str,
        goal: LearningGoal,
        idempotency_key: str,
        version: PathVersion,
        warnings: list[str],
        generation_provider: str,
        now: datetime,
    ) -> "LearningPlan":
        normalized_title = title.strip()
        if not 1 <= len(normalized_title) <= 160:
            raise LearningDomainError("学习计划名称长度必须为 1 到 160 个字符")
        if not idempotency_key.strip():
            raise LearningDomainError("缺少幂等键")
        return cls(
            id=plan_id,
            owner_user_id=owner_user_id,
            title=normalized_title,
            goal=goal,
            idempotency_key=idempotency_key.strip(),
            status=PlanStatus.DRAFT,
            versions=[version],
            progress_records=[],
            assessments=[],
            adjustments=[],
            created_at=now,
            updated_at=now,
            warnings=list(warnings),
            generation_provider=generation_provider,
        )

    @property
    def current_version(self) -> PathVersion:
        return max(self.versions, key=lambda version: version.version_number)

    def confirm(self, now: datetime) -> None:
        if self.status is not PlanStatus.DRAFT:
            raise LearningDomainError("只有草稿学习计划可以确认")
        if not self.current_version.stages:
            raise LearningDomainError("学习路径没有可执行阶段")
        self.status = PlanStatus.ACTIVE
        self.current_version.stages[0].status = StageStatus.AVAILABLE
        self.confirmed_at = now
        self.updated_at = now

    def rename(self, title: str, now: datetime) -> None:
        normalized = title.strip()
        if not 1 <= len(normalized) <= 160:
            raise LearningDomainError("学习计划名称长度必须为 1 到 160 个字符")
        self.title = normalized
        self.updated_at = now

    def archive(self, now: datetime) -> None:
        if self.status is PlanStatus.ARCHIVED:
            return
        self.status = PlanStatus.ARCHIVED
        self.updated_at = now

    def pause(self, now: datetime) -> None:
        if self.status is not PlanStatus.ACTIVE:
            raise LearningDomainError("只有执行中的学习计划可以暂停")
        self.status = PlanStatus.PAUSED
        self.updated_at = now

    def resume(self, now: datetime) -> None:
        if self.status is not PlanStatus.PAUSED:
            raise LearningDomainError("只有已暂停的学习计划可以恢复")
        self.status = PlanStatus.ACTIVE
        self.updated_at = now

    def adjust_schedule(
        self,
        *,
        expected_version: int,
        weekly_minutes: int,
        target_date: date | None,
        reason: str,
        trim_optional: bool,
        now: datetime,
    ) -> PathVersion:
        if self.status not in {PlanStatus.ACTIVE, PlanStatus.PAUSED}:
            raise LearningDomainError("只有执行中或已暂停的学习计划可以调整安排")
        if self.current_version.version_number != expected_version:
            raise LearningDomainError("学习路径已更新，请刷新后重试")
        normalized_reason = reason.strip()
        if not 1 <= len(normalized_reason) <= 200:
            raise LearningDomainError("调整原因长度必须为 1 到 200 个字符")
        try:
            updated_goal = LearningGoal(
                topic=self.goal.topic,
                goal_statement=self.goal.goal_statement,
                current_level=self.goal.current_level,
                weekly_minutes=weekly_minutes,
                target_date=target_date,
                preference=self.goal.preference,
                notes=self.goal.notes,
            )
        except LearningDomainError as exc:
            raise LearningDomainError(str(exc)) from exc
        new_version = self._clone_version(
            self.current_version,
            now,
            change_reason=f"调整学习安排：{normalized_reason}"[:240],
        )
        if trim_optional:
            for stage in new_version.stages:
                stage.tasks = [
                    task
                    for task in stage.tasks
                    if not task.is_optional or task.status is TaskStatus.COMPLETED
                ]
            new_version.stages = [stage for stage in new_version.stages if stage.tasks]
            for position, stage in enumerate(new_version.stages):
                stage.position = position
                self._reindex_tasks(stage)
        for stage in new_version.stages:
            if stage.all_tasks_completed:
                stage.status = StageStatus.AWAITING_ASSESSMENT
        self.goal = updated_goal
        self.versions.append(new_version)
        self.updated_at = now
        return new_version

    def update_task_notes(self, task_id: UUID, notes: str, now: datetime) -> None:
        if self.status not in {
            PlanStatus.ACTIVE,
            PlanStatus.PAUSED,
            PlanStatus.COMPLETED,
        }:
            raise LearningDomainError("当前学习计划不能编辑任务笔记")
        if len(notes.strip()) > 4000:
            raise LearningDomainError("学习笔记不能超过 4000 个字符")
        _, task = self._find_task(task_id)
        task.notes = notes.strip()
        self.updated_at = now

    def start_task(self, task_id: UUID, now: datetime) -> ProgressRecord:
        self._require_active()
        stage, task = self._find_task(task_id)
        if stage.status not in {StageStatus.AVAILABLE, StageStatus.IN_PROGRESS}:
            raise LearningDomainError("当前阶段尚未开放")
        previous_status = task.status
        task.start(now)
        stage.status = StageStatus.IN_PROGRESS
        record = ProgressRecord(
            id=uuid4(),
            task_id=task.id,
            from_status=previous_status,
            to_status=task.status,
            note="",
            created_at=now,
        )
        self.progress_records.append(record)
        self.updated_at = now
        return record

    def complete_task(
        self,
        task_id: UUID,
        note: str,
        now: datetime,
        *,
        actual_minutes: int | None = None,
    ) -> ProgressRecord:
        self._require_active()
        stage, task = self._find_task(task_id)
        if stage.status not in {StageStatus.AVAILABLE, StageStatus.IN_PROGRESS}:
            raise LearningDomainError("当前阶段尚未开放")
        if len(note.strip()) > 4000:
            raise LearningDomainError("学习笔记不能超过 4000 个字符")
        if actual_minutes is not None and not 1 <= actual_minutes <= 10080:
            raise LearningDomainError("实际学习时长必须在 1 到 10080 分钟之间")
        previous_status = task.status
        task.complete(now)
        record = ProgressRecord(
            id=uuid4(),
            task_id=task.id,
            from_status=previous_status,
            to_status=task.status,
            note=note.strip(),
            created_at=now,
            actual_minutes=actual_minutes,
        )
        if note.strip():
            task.notes = note.strip()
        self.progress_records.append(record)
        if stage.all_tasks_completed:
            stage.status = StageStatus.AWAITING_ASSESSMENT
        self.updated_at = now
        return record

    def assess_stage(
        self,
        *,
        stage_id: UUID,
        result: AssessmentResult,
        evidence: str,
        now: datetime,
    ) -> tuple[Assessment, AdjustmentSuggestion]:
        self._require_active()
        stage = self._find_stage(stage_id)
        if stage.status is not StageStatus.AWAITING_ASSESSMENT:
            raise LearningDomainError("完成当前阶段全部任务后才能进行阶段验证")
        if len(evidence.strip()) > 4000:
            raise LearningDomainError("验证说明不能超过 4000 个字符")

        assessment = Assessment(
            id=uuid4(),
            stage_id=stage.id,
            path_version_id=self.current_version.id,
            result=result,
            evidence=evidence.strip(),
            created_at=now,
        )
        self.assessments.append(assessment)

        next_stage = self._next_stage(stage)
        if result is AssessmentResult.NOT_MASTERED:
            action = AdjustmentAction.REVIEW
            title = f"专项复习：{stage.title}"
            rationale = "阶段验证显示尚未掌握。建议在新版本中加入专项复习任务，再重新验证。"
        elif result is AssessmentResult.PARTIAL:
            stage.status = StageStatus.COMPLETED
            if next_stage is not None:
                next_stage.status = StageStatus.AVAILABLE
            action = AdjustmentAction.PRACTICE
            title = "增加强化练习"
            rationale = "阶段验证显示部分掌握。建议在下一阶段增加强化练习。"
        else:
            stage.status = StageStatus.COMPLETED
            if next_stage is not None:
                next_stage.status = StageStatus.AVAILABLE
            else:
                self.status = PlanStatus.COMPLETED
            action = AdjustmentAction.CONTINUE
            title = "按当前路径继续"
            rationale = "阶段目标已掌握。建议保存本次验证结果并继续后续阶段。"

        suggestion = AdjustmentSuggestion(
            id=uuid4(),
            assessment_id=assessment.id,
            source_version=self.current_version.version_number,
            action=action,
            title=title,
            rationale=rationale,
            status=AdjustmentStatus.SUGGESTED,
            created_at=now,
        )
        self.adjustments.append(suggestion)
        self.updated_at = now
        return assessment, suggestion

    def apply_adjustment(self, adjustment_id: UUID, now: datetime) -> PathVersion:
        self._require_active_or_completed()
        suggestion = self._find_adjustment(adjustment_id)
        if suggestion.status is not AdjustmentStatus.SUGGESTED:
            raise LearningDomainError("该调整建议已处理")

        current = self.current_version
        new_version = self._clone_version(current, now)
        if suggestion.action is AdjustmentAction.REVIEW:
            stage = self._stage_for_assessment(new_version, suggestion.assessment_id)
            stage.tasks.insert(0, self._remediation_task(stage, suggestion, now))
            self._reindex_tasks(stage)
            stage.status = StageStatus.IN_PROGRESS
        elif suggestion.action is AdjustmentAction.PRACTICE:
            source_stage = self._next_stage_in_version(current, suggestion)
            if source_stage is None:
                source_stage = self._stage_for_assessment(current, suggestion.assessment_id)
            target = self._stage_by_position(new_version, source_stage.position)
            target.tasks.insert(0, self._remediation_task(target, suggestion, now))
            self._reindex_tasks(target)
            target.status = StageStatus.AVAILABLE

        suggestion.status = AdjustmentStatus.APPLIED
        suggestion.applied_at = now
        self.versions.append(new_version)
        self.updated_at = now
        return new_version

    def dismiss_adjustment(self, adjustment_id: UUID, now: datetime) -> None:
        suggestion = self._find_adjustment(adjustment_id)
        if suggestion.status is not AdjustmentStatus.SUGGESTED:
            raise LearningDomainError("该调整建议已处理")
        suggestion.status = AdjustmentStatus.DISMISSED
        self.updated_at = now

    def _find_stage(self, stage_id: UUID) -> LearningStage:
        for stage in self.current_version.stages:
            if stage.id == stage_id:
                return stage
        raise LearningDomainError("学习阶段不存在")

    def _find_task(self, task_id: UUID) -> tuple[LearningStage, LearningTask]:
        for stage in self.current_version.stages:
            for task in stage.tasks:
                if task.id == task_id:
                    return stage, task
        raise LearningDomainError("学习任务不存在")

    def _find_adjustment(self, adjustment_id: UUID) -> AdjustmentSuggestion:
        for suggestion in self.adjustments:
            if suggestion.id == adjustment_id:
                return suggestion
        raise LearningDomainError("调整建议不存在")

    def _require_active(self) -> None:
        if self.status is not PlanStatus.ACTIVE:
            raise LearningDomainError("学习计划当前不可执行")

    def _require_active_or_completed(self) -> None:
        if self.status not in {PlanStatus.ACTIVE, PlanStatus.COMPLETED}:
            raise LearningDomainError("学习计划当前不可调整")

    def _next_stage(self, stage: LearningStage) -> LearningStage | None:
        return self._next_stage_in_version(self.current_version, None, stage=stage)

    def _next_stage_in_version(
        self,
        version: PathVersion,
        suggestion: AdjustmentSuggestion | None,
        *,
        stage: LearningStage | None = None,
    ) -> LearningStage | None:
        source_stage = stage
        if source_stage is None and suggestion is not None:
            assessment = next(
                item for item in self.assessments if item.id == suggestion.assessment_id
            )
            source_stage = next(item for item in version.stages if item.id == assessment.stage_id)
        if source_stage is None:
            raise LearningDomainError("无法定位阶段")
        return next(
            (item for item in version.stages if item.position == source_stage.position + 1),
            None,
        )

    def _stage_for_assessment(
        self,
        version: PathVersion,
        assessment_id: UUID,
    ) -> LearningStage:
        assessment = next(item for item in self.assessments if item.id == assessment_id)
        source = next(
            item for item in self.current_version.stages if item.id == assessment.stage_id
        )
        return self._stage_by_position(version, source.position)

    def _stage_by_position(self, version: PathVersion, position: int) -> LearningStage:
        for stage in version.stages:
            if stage.position == position:
                return stage
        raise LearningDomainError("目标阶段不存在")

    def _clone_version(
        self,
        current: PathVersion,
        now: datetime,
        *,
        change_reason: str = "应用阶段验证调整建议",
    ) -> PathVersion:
        task_id_map = {task.id: uuid4() for stage in current.stages for task in stage.tasks}
        stages: list[LearningStage] = []
        for stage in current.stages:
            stage_id = uuid4()
            tasks = [
                LearningTask(
                    id=task_id_map[task.id],
                    title=task.title,
                    description=task.description,
                    objective=task.objective,
                    estimated_minutes=task.estimated_minutes,
                    completion_criteria=task.completion_criteria,
                    position=task.position,
                    status=task.status,
                    started_at=task.started_at,
                    completed_at=task.completed_at,
                    notes=task.notes,
                    knowledge_keys=list(task.knowledge_keys),
                    depends_on_task_ids=[
                        task_id_map[item]
                        for item in task.depends_on_task_ids
                        if item in task_id_map
                    ],
                    is_optional=task.is_optional,
                )
                for task in stage.tasks
            ]
            stages.append(
                LearningStage(
                    id=stage_id,
                    title=stage.title,
                    objective=stage.objective,
                    position=stage.position,
                    tasks=tasks,
                    status=stage.status,
                )
            )
        return PathVersion(
            id=uuid4(),
            version_number=current.version_number + 1,
            change_reason=change_reason,
            stages=stages,
            created_at=now,
        )

    def _remediation_task(
        self,
        stage: LearningStage,
        suggestion: AdjustmentSuggestion,
        now: datetime,
    ) -> LearningTask:
        return LearningTask(
            id=uuid4(),
            title=suggestion.title,
            description="根据阶段验证结果完成针对性复习和强化练习。",
            objective=stage.objective,
            estimated_minutes=60,
            completion_criteria="完成复习记录并通过再次验证。",
            position=0,
            status=TaskStatus.NOT_STARTED,
        )

    @staticmethod
    def _reindex_tasks(stage: LearningStage) -> None:
        for position, task in enumerate(stage.tasks):
            task.position = position
