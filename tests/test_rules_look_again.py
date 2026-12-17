import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.schemas import Observation


def _plan(text):
    obs = Observation(t=0.0, frame=0, holding=None)
    return [(c.skill, c.args) for c in RulesPlanner().plan(text, obs, [])]


@pytest.mark.parametrize("text", [
    "Look again.",
    "Please look again.",
    "Look again now.",
    "Look again, please.",
    "Can you look again?",
])
def test_look_again_plans_detect(text):
    assert _plan(text) == [("detect", {})]
    assert _plan(text) == _plan("Look around.")
    assert _plan(text) == _plan("What do you see?")


@pytest.mark.parametrize("text,expected", [
    ("Look around.", [("detect", {})]),
    ("What do you see?", [("detect", {})]),
    ("Look again at the red block.", [("look_at", {"target": "red_block"})]),
    ("Look at the red block.", [("look_at", {"target": "red_block"})]),
    ("You looked again.", []),
])
def test_unchanged_cases(text, expected):
    assert _plan(text) == expected
