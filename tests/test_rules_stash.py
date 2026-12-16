"""Rules planner: "stash <object> in the box" is a delivery, like "put ... in the box".

On the base planner the into-box branch did not know the verb "stash", so the
instruction fell through every later branch and returned no plan at all.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.runtime import Runtime
from bruhos.schemas import Observation
from bruhos.sim.kinematic import SimBody

FULL = [("detect", {"target": "red_block"}), ("walk_toward", {"target": "red_block"}),
        ("grab", {}), ("walk_toward", {"target": "box"}), ("release", {})]


def _plan(text, holding=None):
    obs = Observation(t=0.0, frame=0, holding=holding)
    return [(c.skill, c.args) for c in RulesPlanner().plan(text, obs, [])]


@pytest.mark.parametrize("text", [
    "Stash the red block in the box.",
    "Stash the red block into the box.",
    "Stash the red cube inside the basket.",
])
def test_stash_into_box_plans_the_delivery(text):
    assert _plan(text) == FULL


def test_stash_it_while_holding_walks_straight_to_the_box():
    assert _plan("Stash it in the box.", holding="red_block") == [
        ("walk_toward", {"target": "box"}), ("release", {})]


def test_episode_stashes_the_block_in_the_box():
    body = SimBody()
    ep = Runtime(body, RulesPlanner()).run("Stash the red block in the box.")
    assert ep.success, ep.end_reason
    assert "in_box:red_block" in body.world.events


def test_stash_without_a_box_destination_is_unchanged():
    # No box/bin/basket destination: still no plan, exactly as before this change.
    assert _plan("Stash the red block.") == []
