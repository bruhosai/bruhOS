"""A delivery whose destination is named before its object must target that object.

The rules planner extracted the delivery object only from the text before
"in/into/to the box", so "Put in the box the blue block" planned a generic
"block" delivery: in the sim it grabbed the nearer red block, put that in
the box, and reported success while the named blue block never moved.
"""

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.runtime import Runtime
from bruhos.schemas import Observation
from bruhos.sim.kinematic import SimBody


def _plan(instruction, holding=None):
    obs = Observation(t=0.0, frame=0, holding=holding)
    return [(c.skill, dict(c.args)) for c in RulesPlanner().plan(instruction, obs, [])]


def _delivery(target):
    return [("detect", {"target": target}), ("walk_toward", {"target": target}),
            ("grab", {}), ("walk_toward", {"target": "box"}), ("release", {})]


def test_put_in_the_box_the_blue_block_targets_blue():
    assert _plan("Put in the box the blue block.") == _delivery("blue_block")


def test_fronted_destination_targets_named_object():
    assert _plan("In the box, put the green cube.") == _delivery("green_block")


def test_fronted_delivery_puts_named_block_in_box():
    body = SimBody()
    ep = Runtime(body, RulesPlanner()).run("Put in the box the blue block.")
    assert ep.success, ep.end_reason
    assert "in_box:blue_block" in body.world.events
    assert "in_box:red_block" not in body.world.events


def test_normal_order_and_held_pronoun_unchanged():
    assert _plan("Put the blue block in the box.") == _delivery("blue_block")
    assert _plan("Put it in the box.", holding="red_block") == [
        ("walk_toward", {"target": "box"}), ("release", {})]
