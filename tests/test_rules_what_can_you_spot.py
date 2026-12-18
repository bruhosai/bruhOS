import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.schemas import Observation


def _plan(text):
    obs = Observation(t=0.0, frame=0, holding=None)
    return [(c.skill, c.args) for c in RulesPlanner().plan(text, obs, [])]


@pytest.mark.parametrize("text", [
    "What can you spot?",
    "Hey, what can you spot?",
    "What can you spot here?",
    "What can you spot around you?",
    "What can you spot nearby?",
])
def test_what_can_you_spot_plans_scan(text):
    assert _plan(text) == [("detect", {})]
    assert _plan(text) == _plan("What do you see?")
    assert _plan(text) == _plan("Look around.")


@pytest.mark.parametrize("text,expected", [
    ("What do you see?", [("detect", {})]),
    ("Look around.", [("detect", {})]),
    ("Look at the red block.", [("look_at", {"target": "red_block"})]),
    ("Take the red block.", [("walk_toward", {"target": "red_block"}), ("grab", {})]),
    ("What red block can you spot?", []),
])
def test_unchanged_forms(text, expected):
    assert _plan(text) == expected
