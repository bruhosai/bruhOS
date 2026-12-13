"""A fallen robot must not be stood up for a stop / no-plan instruction."""

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.runtime import Runtime
from bruhos.sim.kinematic import SimBody, World


def _fallen_body() -> SimBody:
    world = World.tabletop()
    world.fallen = True
    world.fell_forward = True
    return SimBody(world)


def test_stop_instruction_does_not_recover_a_fallen_robot():
    body = _fallen_body()
    ep = Runtime(body, RulesPlanner()).run("Stop.")
    assert ep.success and ep.end_reason == "stopped"
    assert body.world.fallen
    assert "stood_up" not in body.world.events
    assert ep.recoveries == 0


def test_no_plan_instruction_does_not_recover_a_fallen_robot():
    body = _fallen_body()
    ep = Runtime(body, RulesPlanner()).run("Do a backflip.")
    assert not ep.success and ep.end_reason == "no plan for instruction"
    assert body.world.fallen
    assert "stood_up" not in body.world.events
    assert ep.recoveries == 0


def test_actionable_instruction_still_recovers_first():
    body = _fallen_body()
    ep = Runtime(body, RulesPlanner()).run("Wave hello.")
    assert ep.success, ep.end_reason
    assert not body.world.fallen
    assert "stood_up" in body.world.events
    assert ep.recoveries == 1
