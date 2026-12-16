"""Rules planner: "chuck <object> into the box" is a put-in-box, like "throw".

On the base planner the into-box branch did not know the verb "chuck", so the
instruction fell through every later branch and returned no plan at all.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.runtime import Runtime
from bruhos.schemas import Observation
from bruhos.sim.kinematic import SimBody


def _plan(text, holding=None):
    obs = Observation(t=0.0, frame=0, holding=holding)
    return [(c.skill, c.args) for c in RulesPlanner().plan(text, obs, [])]


def _into_box(target):
    return [("detect", {"target": target}),
            ("walk_toward", {"target": target}),
            ("grab", {}),
            ("walk_toward", {"target": "box"}),
            ("release", {})]


@pytest.mark.parametrize("text,target", [
    ("Chuck the red block into the box.", "red_block"),
    ("Chuck the red cube into the bin.", "red_block"),
    ("Chuck the blue block into the basket.", "blue_block"),
])
def test_chuck_into_box_plans_the_put_in_box(text, target):
    assert _plan(text) == _into_box(target)


def test_chuck_it_into_box_while_holding_releases_over_box():
    assert _plan("Chuck it into the box.", holding="red_block") == [
        ("walk_toward", {"target": "box"}), ("release", {})]


def test_episode_chucks_the_block_into_the_box():
    body = SimBody()
    ep = Runtime(body, RulesPlanner()).run("Chuck the red block into the box.")
    assert ep.success, ep.end_reason
    assert "in_box:red_block" in body.world.events


def test_chuck_without_a_box_destination_is_unchanged():
    # No box destination named: still no plan, exactly as before this change.
    assert _plan("Chuck the red block.") == []
