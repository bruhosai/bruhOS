import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.schemas import Observation


def _plan(text):
    calls = RulesPlanner().plan(text, Observation(t=0.0, frame=0, holding=None), [])
    return [(call.name, call.args) for call in calls]


@pytest.mark.parametrize(
    "text",
    [
        "Look closely.",
        "Please look closely.",
        "look closely",
        "Can you look closely?",
        "Look closely please.",
    ],
)
def test_look_closely_plans_a_bare_detect(text):
    assert _plan(text) == [("detect", {})]


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("look around", [("detect", {})]),
        ("what do you see", [("detect", {})]),
        ("look closely at the red block", [("look_at", {"target": "red_block"})]),
        ("look at the red block", [("look_at", {"target": "red_block"})]),
        ("you looked closely", []),
    ],
)
def test_look_closely_neighbours_unchanged(text, expected):
    assert _plan(text) == expected
