"""Rules planner: "heave <object> into the box" is a delivery, like "throw ... into the box".

On the base planner the into-box branch did not know the verb "heave", so the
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
    "Heave the red block into the box.",
    "Heave the red block in the box.",
    "Heave the red cube inside the basket.",
])
def test_heave_into_box_plans_the_delivery(text):
    assert _plan(text) == FULL
    assert _plan(text) == _plan(text.replace("Heave", "Throw"))


def test_heave_it_while_holding_walks_straight_to_the_box():
    assert _plan("Heave it into the box.", holding="red_block") == [
        ("walk_toward", {"target": "box"}), ("release", {})]


def test_episode_heaves_the_block_in_the_box():
    body = SimBody()
    ep = Runtime(body, RulesPlanner()).run("Heave the red block into the box.")
    assert ep.success, ep.end_reason
    assert "in_box:red_block" in body.world.events


def test_heave_without_a_box_destination_is_unchanged():
    # No box/bin/basket destination: still no plan, exactly as before this change.
    assert _plan("Heave the red block.") == []
