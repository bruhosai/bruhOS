import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.schemas import Observation


def _plan(text):
    obs = Observation(t=0.0, frame=0, holding=None)
    return [(c.skill, c.args) for c in RulesPlanner().plan(text, obs, [])]


@pytest.mark.parametrize("text", [
    "Describe the scene.",
    "Hey, describe the scene.",
    "Please describe the scene.",
    "Describe the scene around you.",
    "Can you describe the scene?",
])
def test_describe_the_scene_plans_scan(text):
    assert _plan(text) == [("detect", {})]
    assert _plan(text) == _plan("What do you see?")
    assert _plan(text) == _plan("Look around.")


@pytest.mark.parametrize("text,expected", [
    ("What do you see?", [("detect", {})]),
    ("Look around.", [("detect", {})]),
    ("Look at the red block.", [("look_at", {"target": "red_block"})]),
    ("Describe what you heard.", []),
    ("Describe what you saw.", []),
])
def test_unchanged_forms(text, expected):
    assert _plan(text) == expected
