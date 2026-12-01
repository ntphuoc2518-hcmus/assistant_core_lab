"""Lab 9 Part C3 — Tests for Docker Compose configuration (assigned to Tinh Ha)."""

from __future__ import annotations

import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
COMPOSE_PATH = ROOT / "compose.yaml"


def _load_compose() -> dict:
    assert COMPOSE_PATH.exists(), "compose.yaml must exist at repository root"
    if importlib.util.find_spec("yaml") is not None:
        import yaml

        data = yaml.safe_load(COMPOSE_PATH.read_text(encoding="utf-8"))
        assert isinstance(data, dict)
        return data
    return {}


def test_compose_file_exists_and_has_required_sections() -> None:
    text = COMPOSE_PATH.read_text(encoding="utf-8")
    assert "services:" in text
    assert "api:" in text
    assert "ui:" in text
    assert "volumes:" in text
    assert "assistant-data:" in text


def test_compose_api_service_config() -> None:
    data = _load_compose()
    if not data:
        return
    svc = data.get("services", {})
    assert "api" in svc

    api = svc["api"]
    assert api.get("env_file") in (".env", [".env"])
    assert "8000:8000" in [str(p) for p in api.get("ports", [])]

    env = api.get("environment", {})
    if isinstance(env, dict):
        assert env.get("DATABASE_URL") == "sqlite:////data/assistant.db"
    else:
        assert "DATABASE_URL=sqlite:////data/assistant.db" in [str(e) for e in env]

    volumes = [str(v) for v in api.get("volumes", [])]
    assert "assistant-data:/data" in volumes

    hc = api.get("healthcheck", {})
    assert hc, "api service must define a healthcheck"
    assert "/health" in str(hc.get("test", ""))


def test_compose_ui_service_connects_to_api_when_healthy() -> None:
    data = _load_compose()
    if not data:
        return
    svc = data.get("services", {})
    assert "ui" in svc

    ui = svc["ui"]
    assert "8501:8501" in [str(p) for p in ui.get("ports", [])]

    ui_env = str(ui.get("environment", ""))
    assert "http://api:8000" in ui_env
    assert "127.0.0.1" not in ui_env
    assert "localhost" not in ui_env

    depends = ui.get("depends_on", {})
    assert isinstance(depends, dict) and "api" in depends
    assert depends["api"].get("condition") == "service_healthy"


def test_compose_named_volume_declared() -> None:
    data = _load_compose()
    if not data:
        return
    vols = data.get("volumes", {})
    assert isinstance(vols, dict) and "assistant-data" in vols
