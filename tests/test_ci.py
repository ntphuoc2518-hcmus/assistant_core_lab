"""Lab 9 Part C4 — Tests for GitHub Actions CI workflow (assigned to Phung Quang Minh)."""

from __future__ import annotations

import importlib.util
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CI_PATH = ROOT / ".github" / "workflows" / "ci.yml"


def _load_ci() -> dict:
    assert CI_PATH.exists(), ".github/workflows/ci.yml must exist"
    if importlib.util.find_spec("yaml") is not None:
        import yaml

        data = yaml.safe_load(CI_PATH.read_text(encoding="utf-8"))
        assert isinstance(data, dict)
        return data
    return {}


def _ci_code_only() -> str:
    text = CI_PATH.read_text(encoding="utf-8")
    return "\n".join(line for line in text.splitlines() if not line.strip().startswith("#"))


def test_ci_triggers_and_jobs_exist() -> None:
    text = _ci_code_only()
    assert "pull_request" in text
    assert "push" in text
    data = _load_ci()
    if not data:
        return
    # PyYAML parses unquoted 'on' key as boolean True in YAML 1.1
    triggers = data.get("on") if "on" in data else data.get(True, {})
    assert "pull_request" in triggers
    assert "push" in triggers
    jobs = data.get("jobs", {})
    assert "test" in jobs
    assert "docker" in jobs


def test_ci_test_job_runs_python312_checks_offline() -> None:
    text = _ci_code_only()
    assert 'python-version: "3.12"' in text
    assert "ruff check" in text
    assert re.search(r"run:\s*pytest\b", text)
    assert "python redteam/run_redteam.py" in text
    assert "python eval/compare_paths.py" in text

    data = _load_ci()
    if not data:
        return
    test_job = data["jobs"]["test"]
    env = test_job.get("env", {})
    assert env.get("LLM_PROVIDER") == "stub"
    assert not env.get("LLM_API_KEY")


def test_ci_docker_job_depends_on_test_builds_both_images_and_smoke_tests() -> None:
    text = _ci_code_only()
    assert "docker build" in text
    assert "Dockerfile.ui" in text
    assert "github.sha" in text
    assert "SESSION_SALT=" in text
    assert "LLM_PROVIDER=stub" in text
    assert "/health" in text

    data = _load_ci()
    if not data:
        return
    docker_job = data["jobs"]["docker"]
    assert docker_job.get("needs") in ("test", ["test"])
