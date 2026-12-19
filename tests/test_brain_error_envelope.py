"""A chat-completions reply with no usable choice must be a clean plan rejection.

OpenAI-compatible servers can answer HTTP 200 with an ``error`` envelope, an
empty ``choices`` list, or a ``refusal`` message with ``content: null``.
Indexing ``choices[0]`` blindly turned those into IndexError/KeyError, which
escapes Runtime._plan's ValueError handling: no rejected step is recorded and
the episode ends with a cryptic "brain error: list index out of range".
"""
import json

import pytest

from bruhos.brain.adapters.openai import OpenAICompatPlanner
from bruhos.runtime import Runtime
from bruhos.schemas import Observation
from bruhos.sim.kinematic import SimBody


def _planner(payload):
    return OpenAICompatPlanner(
        base_url="https://x/v1", api_key="",
        transport=lambda *a: json.dumps(payload).encode())


@pytest.mark.parametrize("payload,match", [
    ({"error": {"message": "model not found"}}, "model not found"),
    ({"choices": []}, "no choices"),
    ({"choices": [{"message": {"content": None, "refusal": "cannot help"}}]}, "cannot help"),
    ({"choices": [{"message": {"content": None}}]}, "no content"),
])
def test_unusable_reply_is_value_error(payload, match):
    with pytest.raises(ValueError, match=match):
        _planner(payload).plan("Wave.", Observation(0.0, 1), [])


def test_empty_choices_episode_is_plan_rejected_not_brain_error():
    ep = Runtime(SimBody(), _planner({"choices": []})).run("Wave hello.")
    assert not ep.success
    assert ep.end_reason.startswith("plan rejected"), ep.end_reason
    assert [s.kind for s in ep.steps] == ["rejected"]
