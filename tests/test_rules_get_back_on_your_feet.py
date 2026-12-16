"""Rules planner: "get back on your feet" is standing up, like "get back up".

On the base planner the stand-up branch knew "stand up", "get up" and
"get back up" but not the equally ordinary "get back on your feet", so the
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
    "Get back on your feet.",
    "Please get back on your feet.",
    "Can you get back on your feet?",
    "Get back on your feet now.",
])
def test_get_back_on_your_feet_plans_stand_up(text):
    assert _plan(text) == [("stand_up", {})]
    assert _plan(text) == _plan("Stand up.")
    assert _plan(text) == _plan("Get back up.")


def test_episode_gets_back_on_its_feet():
    ep = Runtime(SimBody(), RulesPlanner()).run("Get back on your feet.")
    assert ep.success, ep.end_reason
    assert [c["skill"] for c in ep.plan] == ["stand_up"]


def test_get_a_target_is_unchanged():
    # "get" with a named target is still a pick-up, not standing up.
    assert _plan("Get the red block.") == [
        ("walk_toward", {"target": "red_block"}), ("grab", {})]


def test_got_back_on_your_feet_is_unchanged():
    # Past tense is not an instruction and stays no plan, as before.
    assert _plan("Got back on your feet.") == []
