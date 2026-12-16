"""Rules planner: "tell me what you see" is a scan, like "what do you see".

On the base planner the scan branch knew "what do you see" and "look
around" but not the equally ordinary "tell me what you see", so the
instruction fell through every branch and returned no plan at all.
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
    "Tell me what you see.",
    "Please tell me what you see.",
    "Tell me what you see around you.",
    "Can you tell me what you see?",
])
def test_tell_me_what_you_see_plans_the_scan(text):
    assert _plan(text) == [("detect", {})]
    assert _plan(text) == _plan("What do you see?")


def test_episode_tells_what_it_sees():
    ep = Runtime(SimBody(), RulesPlanner()).run("Tell me what you see.")
    assert ep.success, ep.end_reason
    assert [c["skill"] for c in ep.plan] == ["detect"]


def test_look_at_a_target_is_unchanged():
    assert _plan("Look at the red block.") == [("look_at", {"target": "red_block"})]


def test_tell_me_what_you_saw_is_unchanged():
    # Whole-phrase matching only: the past tense stays no plan, as before.
    assert _plan("Tell me what you saw.") == []


def test_named_target_stays_targeted():
    assert _plan("Tell me what you see near the red block.") == [
       ("detect", {"target": "red_block"})]
