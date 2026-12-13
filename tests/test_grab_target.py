"""A grab must not certify success when a different object is the one in reach."""

from bruhos.brain import make_planner
from bruhos.runtime import Runtime
from bruhos.schemas import SkillCall, Status
from bruhos.sim.kinematic import SimBody, World, WorldObject
from bruhos.skills import SkillContext, run_skill


def _two_blocks():
    # Blue is nearer and inside the grab cone; the grab primitive takes the
    # nearest reachable object, so an untargeted grab picks blue, not red.
    world = World(objects=[
        WorldObject("block", "red", 0.11, 0.0),
        WorldObject("block", "blue", 0.09, 0.01),
        WorldObject("box", None, 0.9, 0.0),
    ])
    return SimBody(world)


def test_grab_refuses_when_a_different_object_is_nearest_in_reach():
    body = _two_blocks()
    # Walk one step in, as walk_toward(red_block) does before the grab.
    assert body.act("forward")
    out = run_skill(SkillContext(body), SkillCall("grab", {"target": "red_block"}))
    assert out.status is Status.FAILED
    assert body.world.holding is None
    assert not any(e.startswith("grab:") for e in body.world.events)


def test_grab_named_object_when_it_is_nearest_in_reach():
    world = World(objects=[
        WorldObject("block", "red", 0.06, 0.0),
        WorldObject("block", "blue", 0.11, 0.01),
    ])
    body = SimBody(world)
    out = run_skill(SkillContext(body), SkillCall("grab", {"target": "red_block"}))
    assert out.status is Status.OK
    assert world.holding is not None and world.holding.name == "red_block"


def test_rules_pickup_does_not_succeed_holding_the_wrong_block():
    body = _two_blocks()
    ep = Runtime(body, make_planner("rules")).run("Pick up the red block.")
    assert not ep.success
    assert body.world.holding is None


def test_rules_put_in_box_does_not_deliver_the_wrong_block():
    body = _two_blocks()
    ep = Runtime(body, make_planner("rules")).run("Put the red block in the box.")
    assert not ep.success
    assert not body.world.get("blue_block").in_box
    assert not body.world.get("red_block").in_box
