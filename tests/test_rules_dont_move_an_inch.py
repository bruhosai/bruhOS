import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.schemas import Observation


def _plan(text):
    calls = RulesPlanner().plan(text, Observation(t=0.0, frame=0, holding=None), [])
    return [(call.skill, call.args) for call in calls]


@pytest.mark.parametrize(
    "text",
    [
        "Don't move an inch.",
        "Please don't move an inch.",
        "Do not move an inch.",
        "Don't move an inch now.",
        "Don't move an inch, please.",
    ],
)
def test_dont_move_an_inch_plans_stop(text):
    assert _plan(text) == [("stop", {})] == _plan("Freeze.") == _plan("Stop.")


def test_bare_move_an_inch_plans_nothing():
    assert _plan("Move an inch.") == []


def test_past_tense_move_an_inch_plans_nothing():
    assert _plan("You didn't move an inch.") == []


def test_move_target_still_walks_toward_it():
    assert _plan("Move the red block.") == [("walk_toward", {"target": "red_block"})]
