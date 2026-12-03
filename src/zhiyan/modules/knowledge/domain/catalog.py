from datetime import UTC, datetime
from uuid import NAMESPACE_URL, UUID, uuid5

from zhiyan.modules.knowledge.domain.entities import (
    KnowledgeDifficulty,
    KnowledgeGraph,
    KnowledgeNode,
    KnowledgeRelation,
    KnowledgeRelationType,
)

_BUILTIN_CREATED_AT = datetime(2026, 1, 1, tzinfo=UTC)


def _node_id(key: str) -> UUID:
    return uuid5(NAMESPACE_URL, f"zhiyan:knowledge:{key}")


def _node(
    key: str,
    name: str,
    description: str,
    difficulty: KnowledgeDifficulty,
    objectives: tuple[str, ...],
) -> KnowledgeNode:
    return KnowledgeNode(
        id=_node_id(key),
        owner_user_id=None,
        key=key,
        name=name,
        description=description,
        topic="Python",
        difficulty=difficulty,
        objectives=objectives,
        verification_method="完成阶段实践并提交可检查成果",
        source="ZhiYan curated knowledge catalog",
        version=1,
        created_at=_BUILTIN_CREATED_AT,
        updated_at=_BUILTIN_CREATED_AT,
    )


_NODES = (
    _node(
        "python:environment",
        "开发环境",
        "解释器、编辑器、虚拟环境和运行调试。",
        KnowledgeDifficulty.BEGINNER,
        ("独立运行 Python 程序", "创建并激活虚拟环境"),
    ),
    _node(
        "python:syntax",
        "语法与数据类型",
        "变量、控制流、函数及常用内置类型。",
        KnowledgeDifficulty.BEGINNER,
        ("使用基础类型表达数据", "拆分可复用函数"),
    ),
    _node(
        "python:data-structures",
        "数据结构与异常处理",
        "常用集合操作、文件读写和异常处理。",
        KnowledgeDifficulty.INTERMEDIATE,
        ("选择合适的数据结构", "处理可恢复错误"),
    ),
    _node(
        "python:object-oriented",
        "面向对象与模块组织",
        "类、对象、封装和项目组织。",
        KnowledgeDifficulty.INTERMEDIATE,
        ("用对象表达业务概念", "组织多模块项目"),
    ),
    _node(
        "python:http",
        "HTTP 与 REST",
        "请求、响应、状态码及资源设计。",
        KnowledgeDifficulty.INTERMEDIATE,
        ("设计 REST 资源", "读写 JSON 请求响应"),
    ),
    _node(
        "python:database",
        "数据库基础",
        "关系模型、SQL 和事务。",
        KnowledgeDifficulty.INTERMEDIATE,
        ("设计关系数据结构", "编写关键查询"),
    ),
    _node(
        "python:web-api",
        "Web API 开发",
        "使用类型模型、路由和依赖实现服务。",
        KnowledgeDifficulty.ADVANCED,
        ("实现带校验的接口", "处理稳定错误响应"),
    ),
    _node(
        "python:testing",
        "自动化测试",
        "领域规则、接口与持久化测试。",
        KnowledgeDifficulty.INTERMEDIATE,
        ("覆盖关键业务规则", "验证错误与授权边界"),
    ),
    _node(
        "python:project",
        "后端项目交付",
        "将结构、持久化、测试和文档组合为可运行项目。",
        KnowledgeDifficulty.ADVANCED,
        ("完成可运行项目", "提交测试和运行说明"),
    ),
)

_RELATION_PAIRS = (
    ("python:environment", "python:syntax", KnowledgeRelationType.PREREQUISITE),
    ("python:syntax", "python:data-structures", KnowledgeRelationType.PREREQUISITE),
    ("python:data-structures", "python:object-oriented", KnowledgeRelationType.PREREQUISITE),
    ("python:syntax", "python:http", KnowledgeRelationType.PREREQUISITE),
    ("python:http", "python:database", KnowledgeRelationType.RELATED),
    ("python:database", "python:web-api", KnowledgeRelationType.PREREQUISITE),
    ("python:object-oriented", "python:web-api", KnowledgeRelationType.PREREQUISITE),
    ("python:testing", "python:project", KnowledgeRelationType.PREREQUISITE),
    ("python:web-api", "python:project", KnowledgeRelationType.PREREQUISITE),
)

_RELATIONS = tuple(
    KnowledgeRelation(
        id=uuid5(NAMESPACE_URL, f"zhiyan:knowledge-relation:{source}:{target}:{kind.value}"),
        owner_user_id=None,
        source_node_id=_node_id(source),
        target_node_id=_node_id(target),
        relation_type=kind,
        created_at=_BUILTIN_CREATED_AT,
    )
    for source, target, kind in _RELATION_PAIRS
)

BUILTIN_KNOWLEDGE = KnowledgeGraph(nodes=list(_NODES), relations=list(_RELATIONS))
