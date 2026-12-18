"""Validate that every container module defines extras, documentation, and tests."""

from __future__ import annotations

import importlib
import inspect
import pkgutil
import re
import sys
from pathlib import Path
from typing import TYPE_CHECKING

if sys.version_info >= (3, 11):
    import tomllib
else:
    import tomli as tomllib  # type: ignore[import-not-found]

if TYPE_CHECKING:
    from types import ModuleType

ROOT = Path(__file__).resolve().parent.parent
PACKAGE_NAME = "testcontainers_community"
PACKAGE_DIR = ROOT / PACKAGE_NAME
PYPROJECT_PATH = ROOT / "pyproject.toml"
DOCS_MODULES_DIR = ROOT / "docs" / "modules"
TESTS_DIR = ROOT / "tests"


def normalize_extra_name(name: str) -> str:
    return re.sub(r"[-_.]+", "-", name).lower()


def load_optional_dependencies() -> set[str]:
    with PYPROJECT_PATH.open("rb") as file:
        pyproject = tomllib.load(file)

    optional_deps = pyproject.get("project", {}).get("optional-dependencies", {})
    return {normalize_extra_name(name) for name in optional_deps}


def import_subpackage(pkg_name: str, pkg_dir: Path) -> tuple[list[ModuleType], list[str]]:
    modules: list[ModuleType] = []
    errors: list[str] = []

    try:
        root_mod = importlib.import_module(pkg_name)
    except Exception as exc:
        errors.append(f"Failed to import package '{pkg_name}': {exc}")
        return modules, errors

    modules.append(root_mod)

    for module_info in pkgutil.walk_packages([str(pkg_dir)], prefix=f"{pkg_name}."):
        try:
            modules.append(importlib.import_module(module_info.name))
        except Exception as exc:
            errors.append(f"Failed to import submodule '{module_info.name}': {exc}")

    return modules, errors


def find_container_classes(pkg_name: str, modules: list[ModuleType]) -> list[str]:
    found: set[str] = set()
    prefix = f"{pkg_name}."

    for mod in modules:
        for name, obj in inspect.getmembers(mod, inspect.isclass):
            if not name.endswith("Container"):
                continue
            if obj.__module__ == pkg_name or obj.__module__.startswith(prefix):
                found.add(name)

    return sorted(found)


def validate_module(module_name: str, container_classes: list[str], optional_deps: set[str]) -> list[str]:
    errors: list[str] = []
    classes_str = ", ".join(container_classes)

    if normalize_extra_name(module_name) not in optional_deps:
        errors.append(
            f"pyproject.toml: missing entry '{module_name}' under [project.optional-dependencies]. "
            f"Add '{module_name} = [...]' (or '{module_name} = []' if it has no extra dependencies)."
        )

    doc_path = DOCS_MODULES_DIR / f"{module_name}.md"
    if not doc_path.is_file():
        errors.append(
            f"docs: missing documentation file 'docs/modules/{module_name}.md' for {classes_str}. "
            f"Create 'docs/modules/{module_name}.md' with usage examples and API reference."
        )
    elif not doc_path.read_text(encoding="utf-8").strip():
        errors.append(
            f"docs: documentation file 'docs/modules/{module_name}.md' is empty. "
            f"Add usage examples and API reference for {classes_str}."
        )

    test_path = TESTS_DIR / f"test_{module_name}.py"
    if not test_path.is_file():
        errors.append(
            f"tests: missing test file 'tests/test_{module_name}.py' for {classes_str}. "
            f"Create 'tests/test_{module_name}.py' with tests covering {classes_str}."
        )
    elif not test_path.read_text(encoding="utf-8").strip():
        errors.append(f"tests: test file 'tests/test_{module_name}.py' is empty. Add tests covering {classes_str}.")

    return errors


def main() -> int:
    if str(ROOT) not in sys.path:
        sys.path.insert(0, str(ROOT))

    optional_deps = load_optional_dependencies()
    failures: dict[str, list[str]] = {}
    validated: list[str] = []

    for entry in sorted(PACKAGE_DIR.iterdir()):
        if not entry.is_dir() or entry.name.startswith(("_", ".")):
            continue

        module_name = entry.name
        pkg_name = f"{PACKAGE_NAME}.{module_name}"
        modules, import_errors = import_subpackage(pkg_name, entry)

        if import_errors:
            failures[module_name] = import_errors
            continue

        container_classes = find_container_classes(pkg_name, modules)
        if not container_classes:
            continue

        module_errors = validate_module(module_name, container_classes, optional_deps)
        if module_errors:
            failures[module_name] = module_errors
        else:
            validated.append(f"{module_name} ({', '.join(container_classes)})")

    if failures:
        sys.stderr.write("Container module validation failed:\n")
        for module_name, errors in failures.items():
            sys.stderr.write(f"\n[{module_name}]\n")
            for error in errors:
                sys.stderr.write(f"  - {error}\n")
        return 1

    sys.stdout.write(f"Validated {len(validated)} container module(s): {', '.join(validated)}\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
