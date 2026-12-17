"""Rules planner: "pick yourself up" is standing up, like "stand up".

On the base planner the stand-up branch knew "stand up", "get up" and
"get back up" but not the equally ordinary "pick yourself up", so the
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
    "Pick yourself up.",
    "Please pick yourself up.",
    "Can you pick yourself up?",
    "Pick yourself up off the floor.",
    "Pick yourself up now.",
])
def test_pick_yourself_up_plans_stand_up(text):
    assert _plan(text) == [("stand_up", {})]
    assert _plan(text) == _plan("Stand up.")
    assert _plan(text) == _plan("Get up.")


def test_episode_picks_itself_up():
    ep = Runtime(SimBody(), RulesPlanner()).run("Pick yourself up.")
    assert ep.success, ep.end_reason
    assert [c["skill"] for c in ep.plan] == ["stand_up"]


def test_pick_up_a_target_is_unchanged():
    # "pick up" with a named target is still a pick-up, not standing up.
    assert _plan("Pick up the red block.") == [
        ("walk_toward", {"target": "red_block"}), ("grab", {})]


def test_pick_yourself_without_up_is_unchanged():
    assert _plan("Pick yourself.") == []


def test_picked_yourself_up_is_unchanged():
    # Past tense stays no plan, as before.
    assert _plan("Picked yourself up.") == []
