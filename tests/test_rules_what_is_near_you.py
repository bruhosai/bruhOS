import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.schemas import Observation


def _plan(text):
    return [(call.skill, call.args) for call in RulesPlanner().plan(text, Observation(), [])]


@pytest.mark.parametrize(
    "text",
    [
        "What is near you?",
        "What is near you now?",
        "So, what is near you?",
        "Tell me, what is near you?",
        "What is near you exactly?",
    ],
)
def test_what_is_near_you_plans_a_scan(text):
    assert _plan(text) == [("detect", {})]
    assert _plan(text) == _plan("What do you see?")
    assert _plan(text) == _plan("Look around.")


def test_near_you_controls():
    assert _plan("What do you see?") == [("detect", {})]
    assert _plan("Look around.") == [("detect", {})]
    assert _plan("Look at the red block.") == [("look_at", {"target": "red_block"})]
    assert _plan("What was near you?") == []
    assert _plan("Near you.") == []
