import ast
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
SOURCE_ROOT = PROJECT_ROOT / "src" / "zhiyan"
CORE_ROOT = SOURCE_ROOT / "core"
MODULES_ROOT = SOURCE_ROOT / "modules"

FORBIDDEN_CORE_PREFIXES = (
    "zhiyan.api",
    "zhiyan.bootstrap",
    "zhiyan.infrastructure",
    "zhiyan.modules",
    "zhiyan.plugins",
    "zhiyan.shared",
)


def imported_modules(path: Path) -> set[str]:
    tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    modules: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            modules.update(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module:
            modules.add(node.module)
    return modules


def test_core_does_not_depend_on_outer_layers() -> None:
    violations: list[str] = []
    for path in CORE_ROOT.rglob("*.py"):
        for module in imported_modules(path):
            if module.startswith(FORBIDDEN_CORE_PREFIXES):
                violations.append(f"{path.relative_to(PROJECT_ROOT)} imports {module}")

    assert violations == []


def test_source_contains_no_reference_project_branding() -> None:
    violations = [
        str(path.relative_to(PROJECT_ROOT))
        for path in SOURCE_ROOT.rglob("*")
        if path.is_file() and "pathmind" in path.name.lower()
    ]
    violations.extend(
        f"{path.relative_to(PROJECT_ROOT)} contains reference branding"
        for path in SOURCE_ROOT.rglob("*")
        if path.is_file()
        and path.suffix in {".py", ".md", ".toml", ".yaml", ".yml"}
        and "pathmind" in path.read_text(encoding="utf-8", errors="ignore").lower()
    )

    assert violations == []


def test_domain_does_not_import_frameworks_or_infrastructure() -> None:
    violations: list[str] = []
    forbidden = (
        "fastapi",
        "sqlalchemy",
        "alembic",
        "zhiyan.api",
        "zhiyan.bootstrap",
        "zhiyan.infrastructure",
        "zhiyan.shared",
    )
    for path in MODULES_ROOT.glob("*/domain/**/*.py"):
        for module in imported_modules(path):
            if module.startswith(forbidden):
                violations.append(f"{path.relative_to(PROJECT_ROOT)} imports {module}")

    assert violations == []


def test_modules_do_not_import_bootstrap_or_other_module_internals() -> None:
    violations: list[str] = []
    for path in MODULES_ROOT.rglob("*.py"):
        relative = path.relative_to(MODULES_ROOT)
        if len(relative.parts) < 2:
            continue
        owner = relative.parts[0]
        for module in imported_modules(path):
            if module.startswith("zhiyan.bootstrap"):
                violations.append(f"{path.relative_to(PROJECT_ROOT)} imports {module}")
            if not module.startswith("zhiyan.modules."):
                continue
            target = module.removeprefix("zhiyan.modules.").split(".", maxsplit=1)[0]
            if target != owner and not module.endswith(".contracts"):
                violations.append(f"{path.relative_to(PROJECT_ROOT)} imports {module}")

    assert violations == []
