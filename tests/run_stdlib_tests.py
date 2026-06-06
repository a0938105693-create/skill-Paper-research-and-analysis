"""Run dependency-free project tests.

The main CI uses pytest, but this runner lets contributors validate the
repository in minimal Python environments without installing packages.
"""

from __future__ import annotations

import importlib
import inspect
import sys
import tempfile
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))


TEST_MODULES = [
    "tests.test_agent",
    "tests.test_discovery",
    "tests.test_models",
    "tests.test_paper_parser",
    "tests.test_prompts",
    "tests.test_router",
    "tests.test_sectioned",
    "tests.test_tools",
]


def main() -> int:
    failures: list[str] = []
    for module_name in TEST_MODULES:
        module = importlib.import_module(module_name)
        for name, func in inspect.getmembers(module, inspect.isfunction):
            if not name.startswith("test_"):
                continue
            try:
                _run_test(func)
            except Exception as exc:  # noqa: BLE001 - this is a tiny test runner.
                failures.append(f"{module_name}.{name}: {exc}")
    if failures:
        print("FAIL")
        for failure in failures:
            print(f"- {failure}")
        return 1
    print("OK")
    return 0


def _run_test(func) -> None:
    signature = inspect.signature(func)
    if "tmp_path" in signature.parameters:
        with tempfile.TemporaryDirectory() as tmp:
            func(Path(tmp))
    else:
        func()


if __name__ == "__main__":
    raise SystemExit(main())
