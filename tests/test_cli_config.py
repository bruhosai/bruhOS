"""CLI config parsing: --brain must not inherit another brain's [brain] settings."""

from bruhos.cli import _brain


def test_brain_override_does_not_inherit_other_brains_config(monkeypatch):
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    monkeypatch.delenv("BRUHOS_LLM_BASE_URL", raising=False)
    monkeypatch.delenv("BRUHOS_LLM_MODEL", raising=False)
    cfg = {"brain": {"name": "lfm3_omni", "base_url": "http://127.0.0.1:8080/v1",
                     "model": "LiquidAI/LFM3-Omni-2B-GGUF", "api_key": "sk-local-secret"}}
    planner = _brain("openai", cfg)
    assert planner.base_url == "https://api.openai.com/v1"
    assert planner.model == "gpt-4o-mini"
    assert planner.api_key != "sk-local-secret"


def test_brain_override_same_name_keeps_config():
    cfg = {"brain": {"name": "openai", "base_url": "http://127.0.0.1:9999/v1", "model": "m1"}}
    planner = _brain("openai", cfg)
    assert planner.base_url == "http://127.0.0.1:9999/v1"
    assert planner.model == "m1"


def test_config_brain_used_when_no_override():
    cfg = {"brain": {"name": "openai", "base_url": "http://127.0.0.1:9999/v1", "model": "m1"}}
    planner = _brain(None, cfg)
    assert planner.base_url == "http://127.0.0.1:9999/v1"
    assert planner.model == "m1"


def test_unnamed_brain_config_applies_to_chosen_brain():
    cfg = {"brain": {"base_url": "http://127.0.0.1:9999/v1", "model": "m1"}}
    planner = _brain("openai", cfg)
    assert planner.base_url == "http://127.0.0.1:9999/v1"
    assert planner.model == "m1"
