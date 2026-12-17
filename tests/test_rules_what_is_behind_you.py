import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.schemas.obs import Observation


def plan(instruction: str):
    calls = RulesPlanner().plan(instruction, Observation(t=0.0, frame=0), [])
    return [(call.skill, call.args) for call in calls]


@pytest.mark.parametrize(
    "instruction",
    [
        "What is behind you?",
        "What is behind you now?",
        "So, what is behind you?",
        "Tell me, what is behind you?",
        "What is behind you, exactly?",
    ],
)
def test_what_is_behind_you_plans_a_scan(instruction):
    assert plan(instruction) == [("detect", {})]
    assert plan(instruction) == plan("What do you see?")
    assert plan(instruction) == plan("Look around.")


def test_existing_scan_and_look_forms_are_unchanged():
    assert plan("What do you see?") == [("detect", {})]
    assert plan("Look around.") == [("detect", {})]
    assert plan("Look at the red block.") == [("look_at", {"target": "red_block"})]


def test_past_tense_and_bare_forms_still_have_no_plan():
    assert plan("What was behind you?") == []
    assert plan("Behind you.") == []
