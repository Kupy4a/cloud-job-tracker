from pathlib import Path

WORKFLOW = Path(".github/workflows/ci.yml")


def test_ci_workflow_runs_tests_and_lint_on_pull_requests_and_pushes() -> None:
    assert WORKFLOW.exists(), "CI workflow is missing"

    text = WORKFLOW.read_text(encoding="utf-8")

    required_parts = [
        "name: CI",
        "push:",
        "pull_request:",
        "python-version: '3.12'",
        "pip install -e '.[dev]'",
        "pytest -q",
        "ruff check .",
    ]
    missing = [part for part in required_parts if part not in text]

    assert missing == []
