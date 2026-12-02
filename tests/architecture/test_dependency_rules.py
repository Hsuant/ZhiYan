import ast
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
SOURCE_ROOT = PROJECT_ROOT / "src" / "zhiyan"
CORE_ROOT = SOURCE_ROOT / "core"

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
