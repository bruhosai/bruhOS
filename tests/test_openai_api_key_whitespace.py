"""A padded API key must not break the placeholder check or the auth header.

Keys copied out of env files / secret stores routinely carry a trailing newline.
Before the fix, ``api_key=" EMPTY "`` missed ``PLACEHOLDER_KEYS`` and tripped the
cleartext guard for a keyless LAN server, and ``api_key="sk-...\\n"`` was sent
verbatim as ``Authorization: Bearer sk-...\\n``, which http.client rejects.
"""

import json

import pytest

from bruhos.brain.adapters.openai import OpenAICompatPlanner
from bruhos.schemas import Observation


def _capture(cap):
    def transport(url, headers, body, timeout):
        cap.append((url, headers, json.loads(body)))
        return json.dumps({"choices": [{"message": {"content": '{"plan": []}'}}]}).encode()
    return transport


def test_padded_real_key_is_trimmed_before_the_header():
    cap = []
    planner = OpenAICompatPlanner(base_url="https://h/v1", model="m",
                                  api_key="  sk-test\n", transport=_capture(cap))
    planner.plan("Wave.", Observation(t=0.0, frame=0), [])
    assert cap[0][1]["Authorization"] == "Bearer sk-test"


def test_env_key_with_trailing_newline_is_trimmed(monkeypatch):
    monkeypatch.setenv("BRUHOS_TEST_KEY", "sk-from-env\n")
    planner = OpenAICompatPlanner(base_url="https://h/v1", model="m",
                                  api_key_env="BRUHOS_TEST_KEY", transport=_capture([]))
    assert planner.api_key == "sk-from-env"


def test_padded_placeholder_is_still_a_placeholder():
    # Keyless LAN server: the padded placeholder must not trip require_secure.
    OpenAICompatPlanner(base_url="http://192.168.1.50:8000/v1", api_key=" EMPTY ")
    OpenAICompatPlanner(base_url="http://192.168.1.50:8000/v1", api_key="  \n")


@pytest.mark.parametrize("bad", ["sk test", "sk\ttest", "sk\ntest", "sk\rtest", "sk\x7ftest", "sk\u200btest", "sk\x81test", "sk-\u00e9test"])
def test_whitespace_inside_the_key_is_refused_at_construction(bad):
    with pytest.raises(ValueError, match="whitespace"):
        OpenAICompatPlanner(base_url="https://h/v1", api_key=bad)
