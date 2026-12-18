import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.schemas import Observation


def _plan(text):
    obs = Observation(t=0.0, frame=0, holding=None)
    return [(c.skill, c.args) for c in RulesPlanner().plan(text, obs, [])]


@pytest.mark.parametrize("text", [
    "What can be seen?",
    "Hey, what can be seen?",
    "What can be seen right now?",
    "What can be seen, please?",
    "Tell me, what can be seen?",
])
def test_what_can_be_seen_plans_scan(text):
    assert _plan(text) == [("detect", {})]
    assert _plan(text) == _plan("What do you see?")
    assert _plan(text) == _plan("Look around.")


@pytest.mark.parametrize("text,expected", [
    ("What do you see?", [("detect", {})]),
    ("Look around.", [("detect", {})]),
    ("Look at the red block.", [("look_at", {"target": "red_block"})]),
    ("What could be seen?", []),
    ("What can be heard?", []),
])
def test_unchanged_forms(text, expected):
    assert _plan(text) == expected
