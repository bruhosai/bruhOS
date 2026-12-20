"""Putting the held object in the box must not plan to detect/grab it again.

Failing-test-first for a reproduced defect: with ``red_block`` already held,
``RulesPlanner`` planned detect/walk_toward/grab for "Put the red block in
the box." The held object is not among the observed objects, so ``detect``
failed after a full scan and the episode failed without ever releasing the
load into the box -- while the pronoun form ("Put it in the box.") already
planned walk_toward(box) + release. With a *different* object held, the
named object cannot be grabbed either, so no plan may be made instead of
driving to a doomed grab.
"""

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.runtime import Runtime
from bruhos.schemas import Observation
from bruhos.sim.kinematic import SimBody, World


def test_put_held_named_object_in_box_releases_it_there():
    world = World.tabletop()
    world.holding = world.get("red_block")
    body = SimBody(world)
    ep = Runtime(body, RulesPlanner()).run("Put the red block in the box.")
    assert ep.success, ep.end_reason
    assert [(c["skill"], c["args"].get("target")) for c in ep.plan] == [
        ("walk_toward", "box"), ("release", None)]
    assert "in_box:red_block" in world.events
    assert world.holding is None


def test_put_named_object_in_box_with_different_object_held_is_no_plan():
    obs = Observation(t=0.0, frame=0, holding="blue_block")
    assert RulesPlanner().plan("Put the red block in the box.", obs, []) == []


def test_put_named_object_in_box_with_generic_holding_releases():
    # Hardware bodies report holding="object" (they cannot name the load), so
    # a named instruction must still release what is in hand into the box.
    obs = Observation(t=0.0, frame=0, holding="object")
    plan = RulesPlanner().plan("Put the red block in the box.", obs, [])
    assert [(c.skill, c.args.get("target")) for c in plan] == [
        ("walk_toward", "box"), ("release", None)]


def test_put_named_object_in_box_with_empty_hand_still_plans_pickup():
    obs = Observation(t=0.0, frame=0, holding=None)
    plan = RulesPlanner().plan("Put the red block in the box.", obs, [])
    assert [c.skill for c in plan] == [
        "detect", "walk_toward", "grab", "walk_toward", "release"]
