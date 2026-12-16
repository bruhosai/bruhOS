"""Rules planner: "describe the room" is a scan, like "scan the room".

On the base planner the scan branch knew "what do you see", "look around",
"what s around" and "scan" but not the equally ordinary "describe the
room", so the instruction fell through every branch and returned no plan.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.runtime import Runtime
from bruhos.schemas import Observation
from bruhos.sim.kinematic import SimBody


def _plan(text, holding=None):
    obs = Observation(t=0.0, frame=0, holding=holding)
    return [(c.skill, c.args) for c in RulesPlanner().plan(text, obs, [])]


@pytest.mark.parametrize("text", [
    "Describe the room.",
    "Please describe the room.",
    "Can you describe the room?",
    "Describe the room now.",
])
def test_describe_the_room_plans_detect(text):
    assert _plan(text) == [("detect", {})]
    assert _plan(text) == _plan("Scan the room.")
    assert _plan(text) == _plan("What do you see?")


def test_episode_describes_the_room():
    ep = Runtime(SimBody(), RulesPlanner()).run("Describe the room.")
    assert ep.success, ep.end_reason
    assert [c["skill"] for c in ep.plan] == ["detect"]


def test_describe_a_target_is_unchanged():
    # Describing a named target is not a room scan and stays no plan.
    assert _plan("Describe the red block.") == []


def test_described_the_room_is_unchanged():
    # Past tense is not an instruction and stays no plan, as before.
    assert _plan("Described the room.") == []
    
