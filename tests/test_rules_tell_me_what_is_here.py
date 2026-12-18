import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.schemas import Observation


def _plan(text):
    obs = Observation(t=0.0, frame=0, holding=None)
    return [(c.skill, c.args) for c in RulesPlanner().plan(text, obs, [])]


@pytest.mark.parametrize("text", [
    "Tell me what is here.",
    "Hey, tell me what is here.",
    "Please tell me what is here.",
    "Tell me what is here right now.",
    "Can you tell me what is here?",
])
def test_tell_me_what_is_here_plans_scan(text):
    assert _plan(text) == [("detect", {})]
    assert _plan(text) == _plan("What do you see?")
    assert _plan(text) == _plan("Look around.")


@pytest.mark.parametrize("text,expected", [
    ("What do you see?", [("detect", {})]),
    ("Look around.", [("detect", {})]),
    ("Look at the red block.", [("look_at", {"target": "red_block"})]),
    ("Tell me what was here.", []),
    ("Tell me what you hear.", []),
])
def test_unchanged_forms(text, expected):
    assert _plan(text) == expected
