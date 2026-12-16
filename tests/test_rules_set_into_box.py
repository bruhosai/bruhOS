"""Rules planner: "set <object> in the box" is a put-in-box, like "put".

On the base planner the into-box branch only knew put/place/drop/bring/
move/carry/throw, so the equally ordinary placement verb "set" fell
through every branch and returned no plan at all.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.runtime import Runtime
from bruhos.schemas import Observation
from bruhos.sim.kinematic import SimBody


def _plan(text, holding=None):
    obs = Observation(t=0.0, frame=0, holding=holding)
    return [(c.skill, c.args) for c in RulesPlanner().plan(text, obs, [])]


def _delivery(target):
    return [("detect", {"target": target}),
            ("walk_toward", {"target": target}), ("grab", {}),
            ("walk_toward", {"target": "box"}), ("release", {})]


@pytest.mark.parametrize("text,target", [
    ("Set the red block in the box.", "red_block"),
    ("Set the blue cube into the bin.", "blue_block"),
    ("Set the ball inside the basket.", "ball"),
])
def test_set_into_box_plans_the_delivery(text, target):
    assert _plan(text) == _delivery(target)


def test_set_matches_put_and_place():
    assert _plan("Set the red block in the box.") == \
        _plan("Put the red block in the box.")
    assert _plan("Set the red block in the box.") == \
        _plan("Place the red block in the box.")


def test_set_it_while_holding():
    assert _plan("Set it in the box.", holding="red_block") == [
        ("walk_toward", {"target": "box"}), ("release", {})]


def test_episode_sets_the_block_in_the_box():
    body = SimBody()
    ep = Runtime(body, RulesPlanner()).run("Set the red block in the box.")
    assert ep.success, ep.end_reason
    assert "in_box:red_block" in body.world.events


def test_unchanged_forms():
    # No box destination, and the gerund: still no plan, as before.
    assert _plan("Set the timer.") == []
    assert _plan("Setting the red block in the box.") == []
