from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.runtime import Runtime
from bruhos.schemas import Observation
from bruhos.sim.kinematic import SimBody, World

P = RulesPlanner()
OBS = Observation(t=0, frame=0)


def skills(text):
    return [(c.skill, c.args) for c in P.plan(text, OBS, [])]


def test_pick_named_object_up_plans_pickup():
    assert skills("Pick the red block up.") == [
        ("walk_toward", {"target": "red_block"}), ("grab", {})]
    assert skills("Pick the blue cube up off the floor.") == [
        ("walk_toward", {"target": "blue_block"}), ("grab", {})]


def test_pick_named_object_up_episode_holds_it():
    world = World.tabletop()
    ep = Runtime(SimBody(world), P).run("Pick the red block up.")
    assert ep.success and world.holding is not None and world.holding.name == "red_block"


def test_separable_pick_does_not_plan_ungrabbable_targets():
    assert skills("Pick the box up.") == []
    assert skills("Pick the yellow ball up.") == []
    assert skills("Pick the line up.") == []
    assert skills("Pick it up.") == []


def test_existing_pickup_and_delivery_forms_unchanged():
    assert skills("Pick up the red block.") == [
        ("walk_toward", {"target": "red_block"}), ("grab", {})]
    assert [s for s, _ in skills("Pick the red block up and put it in the box.")] == [
        "detect", "walk_toward", "grab", "walk_toward", "release"]
