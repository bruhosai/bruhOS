import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.schemas import Observation


def _plan(text):
    obs = Observation(t=0.0, frame=0, holding=None)
    return [(c.skill, c.args) for c in RulesPlanner().plan(text, obs, [])]


@pytest.mark.parametrize(
    "text",
    [
        "What catches your eye?",
        "Hey, what catches your eye?",
        "What catches your eye here?",
        "What catches your eye around you?",
        "What catches your eye nearby?",
    ],
)
def test_what_catches_your_eye_plans_scan(text):
    assert _plan(text) == [("detect", {})]
    assert _plan(text) == _plan("What do you see?")
    assert _plan(text) == _plan("Look around.")


@pytest.mark.parametrize(
    "text,expected",
    [
        ("What do you see?", [("detect", {})]),
        ("Look around.", [("detect", {})]),
        ("Look at the red block.", [("look_at", {"target": "red_block"})]),
        ("Take the red block.", [("walk_toward", {"target": "red_block"}), ("grab", {})]),
        ("What red block catches your eye?", []),
    ],
)
def test_unchanged_forms(text, expected):
    assert _plan(text) == expected
