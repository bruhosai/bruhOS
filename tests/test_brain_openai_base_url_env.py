"""OPENAI_BASE_URL (the standard OpenAI SDK variable) must not be silently ignored.

The planner already defaults api_key_env to OPENAI_API_KEY, so an operator who
exports the standard pair OPENAI_API_KEY + OPENAI_BASE_URL (e.g. pointing at a
local Ollama/vLLM server) reasonably expects both to be honored. Before this
fix the endpoint silently fell back to https://api.openai.com/v1.
"""

from bruhos.brain.adapters.openai import OpenAICompatPlanner


def _planner(monkeypatch, env, **kw):
    for name in ("BRUHOS_LLM_BASE_URL", "OPENAI_BASE_URL", "OPENAI_API_KEY"):
        monkeypatch.delenv(name, raising=False)
    for name, value in env.items():
        monkeypatch.setenv(name, value)
    return OpenAICompatPlanner(api_key="", **kw)


def test_openai_base_url_env_is_honored(monkeypatch):
    p = _planner(monkeypatch, {"OPENAI_BASE_URL": "http://127.0.0.1:11434/v1"})
    assert p.base_url == "http://127.0.0.1:11434/v1"


def test_openai_base_url_trailing_slash_stripped(monkeypatch):
    p = _planner(monkeypatch, {"OPENAI_BASE_URL": "http://127.0.0.1:11434/v1/"})
    assert p.base_url == "http://127.0.0.1:11434/v1"


def test_bruhos_env_takes_precedence_over_openai_env(monkeypatch):
    p = _planner(monkeypatch, {
        "OPENAI_BASE_URL": "http://127.0.0.1:11434/v1",
        "BRUHOS_LLM_BASE_URL": "http://127.0.0.1:8000/v1",
    })
    assert p.base_url == "http://127.0.0.1:8000/v1"


def test_explicit_base_url_takes_precedence_over_both_envs(monkeypatch):
    p = _planner(monkeypatch, {
        "OPENAI_BASE_URL": "http://127.0.0.1:11434/v1",
        "BRUHOS_LLM_BASE_URL": "http://127.0.0.1:8000/v1",
    }, base_url="https://example.com/v1")
    assert p.base_url == "https://example.com/v1"


def test_empty_openai_base_url_falls_back_to_default(monkeypatch):
    p = _planner(monkeypatch, {"OPENAI_BASE_URL": ""})
    assert p.base_url == "https://api.openai.com/v1"


def test_no_env_still_defaults_to_openai(monkeypatch):
    p = _planner(monkeypatch, {})
    assert p.base_url == "https://api.openai.com/v1"
