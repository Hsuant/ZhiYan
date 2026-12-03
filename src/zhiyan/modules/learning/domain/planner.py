from dataclasses import dataclass
from datetime import UTC, date, datetime
from math import ceil
from typing import Protocol
from uuid import uuid4

from zhiyan.modules.learning.domain.entities import (
    LearningGoal,
    LearningStage,
    LearningTask,
    PathVersion,
)
from zhiyan.modules.learning.domain.enums import LearningLevel, LearningPreference, StageStatus


@dataclass(frozen=True)
class GeneratedPath:
    version: PathVersion
    warnings: list[str]
    provider: str


class PathPlanner(Protocol):
    def generate(self, goal: LearningGoal) -> GeneratedPath: ...


@dataclass(frozen=True)
class _TaskTemplate:
    stage: int
    title: str
    description: str
    objective: str
    minutes: int
    criteria: str
    minimum_level: int


_LEVEL_RANK = {
    LearningLevel.BEGINNER: 0,
    LearningLevel.ELEMENTARY: 1,
    LearningLevel.INTERMEDIATE: 2,
    LearningLevel.ADVANCED: 3,
}

_PREFERENCE_LABELS = {
    LearningPreference.READING: "阅读",
    LearningPreference.PRACTICE: "动手实践",
    LearningPreference.VIDEO: "视频学习",
    LearningPreference.MIXED: "综合",
}

_PYTHON_TASKS = (
    _TaskTemplate(
        0,
        "搭建 Python 学习环境",
        "安装 Python、编辑器和虚拟环境，完成第一个可运行脚本。",
        "能够独立运行和调试 Python 代码。",
        90,
        "提交可运行脚本和环境说明。",
        0,
    ),
    _TaskTemplate(
        0,
        "掌握语法与数据类型",
        "学习变量、字符串、数字、列表、字典和基本输入输出。",
        "能够使用基础类型表达和转换数据。",
        150,
        "完成一组基础练习题。",
        0,
    ),
    _TaskTemplate(
        0,
        "控制流、函数与模块",
        "学习条件、循环、函数拆分、参数和模块导入。",
        "能够把一个问题拆成可复用函数。",
        180,
        "完成一个命令行小工具。",
        1,
    ),
    _TaskTemplate(
        0,
        "文件、异常与数据结构",
        "学习文件读写、异常处理和常用数据结构操作。",
        "能够编写能处理错误输入的脚本。",
        180,
        "实现带异常处理的数据读写程序。",
        1,
    ),
    _TaskTemplate(
        1,
        "面向对象与代码组织",
        "学习类、对象、封装和项目目录组织。",
        "能够用对象模型表达业务概念。",
        180,
        "完成一个多模块面向对象练习。",
        2,
    ),
    _TaskTemplate(
        1,
        "HTTP、REST 与 JSON",
        "理解请求、响应、状态码、JSON 和 REST 资源设计。",
        "能够描述一个简单后端 API。",
        120,
        "设计并记录一组 API 合约。",
        1,
    ),
    _TaskTemplate(
        1,
        "数据库与持久化基础",
        "学习表、主键、外键、SQL 查询和事务基础。",
        "能够为小型项目设计关系数据结构。",
        210,
        "提交数据模型和关键查询。",
        2,
    ),
    _TaskTemplate(
        1,
        "FastAPI 服务开发",
        "使用类型模型、路由和依赖实现基础 Web 服务。",
        "能够实现带输入校验的 REST 接口。",
        240,
        "完成可运行的 CRUD API。",
        2,
    ),
    _TaskTemplate(
        2,
        "后端项目结构与错误处理",
        "组织应用层、领域层和数据访问层，并建立稳定错误契约。",
        "能够把业务逻辑与接口层分离。",
        240,
        "完成模块化后端项目骨架。",
        3,
    ),
    _TaskTemplate(
        2,
        "测试与质量检查",
        "为领域规则和 API 编写自动化测试，运行格式、Lint 和类型检查。",
        "能够用自动化测试证明关键行为。",
        180,
        "核心接口测试全部通过。",
        2,
    ),
    _TaskTemplate(
        3,
        "完成小型后端项目",
        "实现一个包含认证、持久化和核心业务闭环的小型项目。",
        "能够独立完成可运行、可测试的后端应用。",
        480,
        "提交项目源码、迁移、测试和运行说明。",
        0,
    ),
)

_GENERIC_TASKS = (
    _TaskTemplate(
        0,
        "明确学习范围与成功标准",
        "拆分目标范围并定义可观察的阶段成果。",
        "形成清晰的学习边界。",
        90,
        "提交目标拆解。",
        0,
    ),
    _TaskTemplate(
        0,
        "建立基础知识框架",
        "梳理核心概念、术语和主要学习材料。",
        "能够解释基础概念之间的关系。",
        150,
        "完成概念图或摘要。",
        0,
    ),
    _TaskTemplate(
        0,
        "完成基础练习",
        "用刻意练习验证基础概念。",
        "暴露理解缺口并形成纠错记录。",
        180,
        "提交练习结果。",
        1,
    ),
    _TaskTemplate(
        1,
        "掌握核心方法",
        "学习该主题最常用的方法和流程。",
        "能够独立应用核心方法。",
        210,
        "完成一项方法应用任务。",
        1,
    ),
    _TaskTemplate(
        1,
        "分析典型案例",
        "拆解一个接近真实场景的案例。",
        "能够识别关键决策和限制。",
        150,
        "提交案例分析。",
        2,
    ),
    _TaskTemplate(
        2,
        "完成综合实践",
        "把多个知识点组合到一项实践成果中。",
        "能够处理跨知识点问题。",
        300,
        "提交可检查的实践成果。",
        1,
    ),
    _TaskTemplate(
        2,
        "复盘并补齐薄弱点",
        "根据练习结果补充薄弱知识和复习计划。",
        "能够解释并修正主要错误。",
        120,
        "提交复盘记录。",
        2,
    ),
    _TaskTemplate(
        3,
        "完成目标验证项目",
        "围绕最终目标完成一项可验证成果。",
        "证明已达到用户定义的能力目标。",
        420,
        "提交成果和自评依据。",
        0,
    ),
)


class RuleBasedPathPlanner:
    """Create a deterministic path when no external AI provider is configured."""

    def generate(self, goal: LearningGoal) -> GeneratedPath:
        templates = _PYTHON_TASKS if "python" in goal.topic.lower() else _GENERIC_TASKS
        level_rank = _LEVEL_RANK[goal.current_level]
        selected = [
            template
            for template in templates
            if template.minimum_level >= level_rank or template.minimum_level == 0
        ]
        stage_titles = self._stage_titles(goal.topic)
        stages: list[LearningStage] = []
        task_positions: dict[int, int] = {}

        for stage_index, title in enumerate(stage_titles):
            stage_tasks = [template for template in selected if template.stage == stage_index]
            tasks: list[LearningTask] = []
            for template in stage_tasks:
                position = task_positions.get(stage_index, 0)
                task_positions[stage_index] = position + 1
                task_id = uuid4()
                tasks.append(
                    LearningTask(
                        id=task_id,
                        title=template.title,
                        description=self._with_preference(
                            template.description,
                            goal.preference,
                        ),
                        objective=template.objective,
                        estimated_minutes=template.minutes,
                        completion_criteria=template.criteria,
                        position=position,
                        knowledge_keys=self._knowledge_keys(goal.topic, template.title),
                        depends_on_task_ids=([tasks[-1].id] if tasks else []),
                        is_optional=self._is_optional(template.title),
                    )
                )
            stages.append(
                LearningStage(
                    id=uuid4(),
                    title=title,
                    objective=f"完成{title}并通过阶段验证。",
                    position=stage_index,
                    tasks=tasks,
                    status=StageStatus.LOCKED,
                )
            )

        stages = [stage for stage in stages if stage.tasks]
        for index, stage in enumerate(stages):
            stage.position = index
        now = datetime.now(tz=UTC)
        version = PathVersion(
            id=uuid4(),
            version_number=1,
            change_reason="根据学习目标生成初始路径",
            stages=stages,
            created_at=now,
        )
        warnings = self._time_warnings(goal, version.estimated_minutes)
        return GeneratedPath(version=version, warnings=warnings, provider="rules")

    @staticmethod
    def _stage_titles(topic: str) -> tuple[str, str, str, str]:
        return (
            f"{topic}基础准备",
            f"{topic}核心能力",
            f"{topic}综合实践",
            f"{topic}目标验证",
        )

    @staticmethod
    def _with_preference(
        description: str,
        preference: LearningPreference,
    ) -> str:
        if preference is LearningPreference.MIXED:
            return description
        return f"{description} 建议优先采用{_PREFERENCE_LABELS[preference]}方式完成。"

    @staticmethod
    def _knowledge_keys(topic: str, title: str) -> list[str]:
        normalized_topic = topic.strip().lower().replace(" ", "-")
        keywords = {
            "环境": "environment",
            "语法": "syntax",
            "数据结构": "data-structures",
            "面向对象": "object-oriented",
            "HTTP": "http",
            "数据库": "database",
            "FastAPI": "web-api",
            "测试": "testing",
            "项目": "project",
        }
        matches = [key for marker, key in keywords.items() if marker.lower() in title.lower()]
        if not matches:
            matches = ["foundations"]
        return [f"{normalized_topic}:{key}" for key in matches]

    @staticmethod
    def _is_optional(title: str) -> bool:
        return title in {"分析典型案例", "复盘并补齐薄弱点"}

    @staticmethod
    def _time_warnings(goal: LearningGoal, estimated_minutes: int) -> list[str]:
        warnings: list[str] = []
        if goal.target_date is None:
            return warnings
        days = max((goal.target_date - date.today()).days, 1)
        available_minutes = ceil(days / 7 * goal.weekly_minutes)
        if available_minutes < estimated_minutes:
            warnings.append(
                f"按当前时间预算，目标日期前约有 {available_minutes} 分钟，"
                f"路径预计需要 {estimated_minutes} 分钟，建议减少范围或增加每周投入。"
            )
        return warnings
