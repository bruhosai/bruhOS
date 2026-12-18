import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.schemas import Observation


def _plan(text):
    obs = Observation(t=0.0, frame=0, holding=None)
    return [(c.skill, c.args) for c in RulesPlanner().plan(text, obs, [])]


@pytest.mark.parametrize("text", [
    "Cast your eyes around.",
    "Hey, cast your eyes around.",
    "Please cast your eyes around.",
    "Cast your eyes around the room.",
    "Can you cast your eyes around?",
])
def test_cast_your_eyes_around_plans_scan(text):
    assert _plan(text) == [("detect", {})]
    assert _plan(text) == _plan("What do you see?")
    assert _plan(text) == _plan("Look around.")


@pytest.mark.parametrize("text,expected", [
    ("What do you see?", [("detect", {})]),
    ("Look around.", [("detect", {})]),
    ("Look at the red block.", [("look_at", {"target": "red_block"})]),
    ("Take the red block.", [("walk_toward", {"target": "red_block"}), ("grab", {})]),
    ("Cast your eyes on the red block.", []),
])
def test_unchanged_forms(text, expected):
    assert _plan(text) == expected
