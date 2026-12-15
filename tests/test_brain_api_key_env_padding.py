import pytest

from bruhos.brain.adapters.openai import OpenAICompatPlanner
from bruhos.cli import _brain


@pytest.mark.parametrize("api_key_env", [
    " OPENAI_API_KEY",
    "OPENAI_API_KEY ",
    "\tOPENAI_API_KEY\n",
])
def test_padded_api_key_env_still_reads_the_named_variable(monkeypatch, api_key_env):
    monkeypatch.setenv("OPENAI_API_KEY", "sk-test-123")
    planner = _brain(None, {"brain": {"name": "openai", "api_key_env": api_key_env}})
    assert planner.api_key == "sk-test-123"


@pytest.mark.parametrize("api_key_env", [
    "OPENAI API KEY",
    "OPENAI_API_KEY=sk-test-123",
])
def test_api_key_env_that_cannot_name_a_variable_is_refused(monkeypatch, api_key_env):
    monkeypatch.setenv("OPENAI_API_KEY", "sk-test-123")
    with pytest.raises(ValueError, match="api_key_env"):
        OpenAICompatPlanner(api_key_env=api_key_env)


def test_explicit_api_key_ignores_api_key_env(monkeypatch):
    monkeypatch.setenv("OPENAI_API_KEY", "sk-from-env")
    planner = OpenAICompatPlanner(api_key="sk-explicit", api_key_env=" OPENAI API KEY ")
    assert planner.api_key == "sk-explicit"
