"""Rules planner: "can you see anything" is a scan, like "what do you see".

On the base planner the scan branch knew "what do you see", "look around",
"what's around" and "scan" but not the equally ordinary "can you see
anything", so the question fell through every branch (no known target is
named, so the see-with-target branch cannot fire either) and returned no
plan at all.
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
    "Can you see anything?",
    "Can you see anything here?",
    "Can you see anything around you?",
    "Please can you see anything?",
])
def test_can_you_see_anything_plans_the_scan(text):
    assert _plan(text) == [("detect", {})]
    assert _plan(text) == _plan("What do you see?")
    assert _plan(text) == _plan("What's around?")


def test_episode_asks_can_you_see_anything():
    ep = Runtime(SimBody(), RulesPlanner()).run("Can you see anything?")
    assert ep.success, ep.end_reason
    assert [c["skill"] for c in ep.plan] == ["detect"]


def test_named_target_is_unchanged():
    assert _plan("Look at the red block.") == [("look_at", {"target": "red_block"})]
    assert _plan("Can you see the red block?") == [("detect", {"target": "red_block"})]


def test_could_you_see_anything_is_unchanged():
    # Whole-phrase matching only: the could-form stays no plan, as before.
    assert _plan("Could you see anything?") == []
