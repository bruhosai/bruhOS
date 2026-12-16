"""Rules planner: "view the room" is a scan, like "look around".

On the base planner the scan branch knew "look around" and "scan" but not
the equally ordinary "view the room", so the instruction fell through
every branch and returned no plan at all.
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
    "View the room.",
    "Please view the room.",
    "Can you view the room?",
    "View the room carefully.",
])
def test_view_the_room_plans_the_scan(text):
    assert _plan(text) == [("detect", {})]
    assert _plan(text) == _plan("Look around.")
    assert _plan(text) == _plan("Scan the room.")


def test_episode_views_the_room():
    ep = Runtime(SimBody(), RulesPlanner()).run("View the room.")
    assert ep.success, ep.end_reason
    assert [c["skill"] for c in ep.plan] == ["detect"]


def test_look_at_a_target_is_unchanged():
    assert _plan("Look at the red block.") == [("look_at", {"target": "red_block"})]


def test_viewed_the_room_past_tense_is_unchanged():
    # Whole-phrase matching only: the past tense stays no plan, as before.
    assert _plan("Viewed the room.") == []
