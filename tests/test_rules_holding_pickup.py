"""A pickup plan must not be made with a full hand.

Failing-test-first for a reproduced defect: with ``blue_block`` already held,
``RulesPlanner`` planned ``walk_toward(red_block)`` + ``grab`` for "Pick up
the red block." The robot drove to the red block, ``grab`` failed with "hand
full", and the runtime replanned the identical plan and failed again. The
planner already receives ``obs.holding``; a pickup it knows cannot succeed
must be refused (no plan) instead of driving the robot to a doomed grab.
Dropping the held object was never asked for, so the planner must not invent
a release either.
"""

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.runtime import Runtime
from bruhos.schemas import Observation
from bruhos.sim.kinematic import SimBody, World


def test_pickup_with_full_hand_is_no_plan():
    obs = Observation(t=0.0, frame=0, holding="blue_block")
    assert RulesPlanner().plan("Pick up the red block.", obs, []) == []


def test_pickup_with_empty_hand_still_plans():
    obs = Observation(t=0.0, frame=0, holding=None)
    plan = RulesPlanner().plan("Pick up the red block.", obs, [])
    assert [c.skill for c in plan] == ["walk_toward", "grab"]


def test_runtime_does_not_drive_to_a_doomed_grab():
    world = World.tabletop()
    world.holding = world.get("blue_block")
    ep = Runtime(SimBody(world), RulesPlanner()).run("Pick up the red block.")
    assert not ep.success
    assert ep.end_reason == "no plan for instruction"
    assert ep.steps == []
    assert (world.x, world.y) == (0.0, 0.0)
    assert world.holding.name == "blue_block"
