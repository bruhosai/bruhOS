import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.runtime import Runtime
from bruhos.sim.kinematic import SimBody


def plan(instruction):
    calls = RulesPlanner().plan(instruction, SimBody().observe(), [])
    return [(call.skill, call.args) for call in calls]


@pytest.mark.parametrize(
    "instruction",
    [
        "Check out the room.",
        "Please check out the room.",
        "Can you check out the room?",
        "Check out the room carefully.",
    ],
)
def test_check_out_the_room_plans_detect_scan(instruction):
    assert plan(instruction) == [("detect", {})]
    assert plan(instruction) == plan("Look around.")
    assert plan(instruction) == plan("Scan the room.")


def test_check_out_the_room_episode_succeeds_with_detect_plan():
    episode = Runtime(SimBody(), RulesPlanner()).run("Check out the room.")
    assert episode.success
    assert [step["skill"] for step in episode.plan] == ["detect"]


def test_named_target_and_past_tense_are_unchanged():
    assert plan("Look at the red block.") == [("look_at", {"target": "red_block"})]
    assert plan("Checked out the room.") == []
