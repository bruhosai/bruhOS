import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.schemas import Observation


def _plan(text):
    obs = Observation(t=0.0, frame=0, holding=None)
    return [(c.skill, c.args) for c in RulesPlanner().plan(text, obs, [])]


@pytest.mark.parametrize("text", [
    "Show me what you see.",
    "Please show me what you see.",
    "Hey, show me what you see.",
    "Show me what you see right now.",
    "Show me what you see, please.",
])
def test_show_me_what_you_see_plans_scan(text):
    assert _plan(text) == [("detect", {})]
    assert _plan(text) == _plan("What do you see?")
    assert _plan(text) == _plan("Look around.")


@pytest.mark.parametrize("text,expected", [
    ("What do you see?", [("detect", {})]),
    ("Look around.", [("detect", {})]),
    ("Look at the red block.", [("look_at", {"target": "red_block"})]),
    ("Show me what you saw.", []),
    ("Show me.", []),
])
def test_unchanged_forms(text, expected):
    assert _plan(text) == expected
