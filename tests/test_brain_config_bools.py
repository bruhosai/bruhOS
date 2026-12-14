"""Quoted TOML booleans must not silently enable brain config flags."""

import pytest

from bruhos.brain.adapters.openai import OpenAICompatPlanner
from bruhos.cli import _brain


@pytest.mark.parametrize("key", ["allow_insecure", "json_mode"])
def test_quoted_false_brain_flag_is_rejected(key):
    cfg = {"brain": {"name": "openai", "base_url": "https://api.openai.com/v1", key: "false"}}
    with pytest.raises((TypeError, ValueError), match=key):
        _brain(None, cfg)


def test_quoted_false_allow_insecure_does_not_bypass_cleartext_guard():
    with pytest.raises((TypeError, ValueError), match="allow_insecure"):
        OpenAICompatPlanner(base_url="http://example.com/v1", api_key="sk-test",
                            allow_insecure="false")


def test_real_booleans_still_work():
    p = OpenAICompatPlanner(base_url="http://example.com/v1", api_key="sk-test",
                            allow_insecure=True, json_mode=False)
    assert p.json_mode is False
