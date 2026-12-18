import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.schemas import Observation


def _plan(text):
    obs = Observation(t=0.0, frame=0, holding=None)
    return [(c.skill, c.args) for c in RulesPlanner().plan(text, obs, [])]


@pytest.mark.parametrize("text", [
    "Is there anything to see?",
    "Hey, is there anything to see?",
    "Is there anything to see right now?",
    "Is there anything to see, please?",
    "Tell me, is there anything to see?",
])
def test_is_there_anything_to_see_plans_scan(text):
    assert _plan(text) == [("detect", {})]
    assert _plan(text) == _plan("What do you see?")
    assert _plan(text) == _plan("Look around.")


@pytest.mark.parametrize("text,expected", [
    ("What do you see?", [("detect", {})]),
    ("Look around.", [("detect", {})]),
    ("Look at the red block.", [("look_at", {"target": "red_block"})]),
    ("Was there anything to see?", []),
    ("Is there anything?", []),
])
def test_unchanged_forms(text, expected):
    assert _plan(text) == expected
