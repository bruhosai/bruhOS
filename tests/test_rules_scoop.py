"""Rules planner: "scoop (up) <object>" is a pickup, like "grab <object>".

On the base planner the pickup branch did not know the verb "scoop", so the
instruction fell through every later branch and returned no plan at all.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.runtime import Runtime
from bruhos.schemas import Observation
from bruhos.sim.kinematic import SimBody


def _plan(text):
    obs = Observation(t=0.0, frame=0)
    return [(c.skill, c.args) for c in RulesPlanner().plan(text, obs, [])]


@pytest.mark.parametrize("text", [
    "Scoop up the red block.",
    "Scoop the red block up.",
    "Scoop the red cube.",
])
def test_scoop_plans_the_pickup(text):
    assert _plan(text) == [("walk_toward", {"target": "red_block"}), ("grab", {})]


def test_scoop_another_colour_targets_that_object():
    assert _plan("Scoop up the blue block.") == [
        ("walk_toward", {"target": "blue_block"}), ("grab", {})]


def test_episode_scoops_up_the_block():
    body = SimBody()
    ep = Runtime(body, RulesPlanner()).run("Scoop up the red block.")
    assert ep.success, ep.end_reason
    assert body.world.holding is not None
    assert body.world.holding.name == "red_block"


def test_scoop_without_a_named_object_is_unchanged():
    # No named target: still no plan, exactly as before this change.
    assert _plan("Scoop up.") == []
