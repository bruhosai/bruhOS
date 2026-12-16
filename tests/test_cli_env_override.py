"""BRUHOS_LLM_* must override [brain] base_url/model from the config file.

The env vars are the documented way to redirect the planner endpoint
(README: ``export BRUHOS_LLM_BASE_URL=...``) without editing the config,
so precedence is env > config file > planner default.
"""

from bruhos.cli import _brain

CFG = {"brain": {"name": "qwen_vl", "base_url": "http://192.168.1.50:8000/v1",
                 "model": "Qwen/Qwen2.5-VL-7B-Instruct"}}


def test_env_overrides_config_file(monkeypatch):
    monkeypatch.setenv("BRUHOS_LLM_BASE_URL", "http://gpu2:8000/v1")
    monkeypatch.setenv("BRUHOS_LLM_MODEL", "Other/Model")
    p = _brain(None, CFG)
    assert p.base_url == "http://gpu2:8000/v1"
    assert p.model == "Other/Model"


def test_config_file_used_without_env(monkeypatch):
    monkeypatch.delenv("BRUHOS_LLM_BASE_URL", raising=False)
    monkeypatch.delenv("BRUHOS_LLM_MODEL", raising=False)
    p = _brain(None, CFG)
    assert p.base_url == "http://192.168.1.50:8000/v1"
    assert p.model == "Qwen/Qwen2.5-VL-7B-Instruct"


def test_blank_env_does_not_override_config_file(monkeypatch):
    monkeypatch.setenv("BRUHOS_LLM_BASE_URL", "  ")
    monkeypatch.setenv("BRUHOS_LLM_MODEL", "")
    p = _brain(None, CFG)
    assert p.base_url == "http://192.168.1.50:8000/v1"
    assert p.model == "Qwen/Qwen2.5-VL-7B-Instruct"


def test_env_not_injected_into_brains_without_endpoint(monkeypatch):
    monkeypatch.setenv("BRUHOS_LLM_BASE_URL", "http://gpu2:8000/v1")
    monkeypatch.setenv("BRUHOS_LLM_MODEL", "Other/Model")
    assert _brain("rules", {}).name == "rules"
    assert _brain("lerobot_policy", {}).name == "lerobot_policy"
