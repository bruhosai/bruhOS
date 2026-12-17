import pytest

from bruhos.brain import make_planner
from bruhos.sim.kinematic import SimBody


def plan(instruction):
    calls = make_planner("rules").plan(instruction, SimBody().observe(), [])
    return [(call.skill, call.args) for call in calls]


@pytest.mark.parametrize(
    "instruction",
    [
        "What do you notice?",
        "What do you notice around you?",
        "What do you notice now?",
        "So, what do you notice?",
        "What do you notice here?",
    ],
)
def test_what_do_you_notice_plans_the_scan(instruction):
    assert plan(instruction) == [("detect", {})]
    assert plan(instruction) == plan("What do you see?")
    assert plan(instruction) == plan("Look around.")


def test_scan_controls_unchanged():
    assert plan("What do you see?") == [("detect", {})]
    assert plan("Look around.") == [("detect", {})]
    assert plan("Look at the red block.") == [("look_at", {"target": "red_block"})]
    assert plan("Notice the red block.") == []
    assert plan("What did you notice?") == []
