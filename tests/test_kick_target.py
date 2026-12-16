"""A kick must not certify success when a different ball is the one in reach."""

from bruhos.brain import make_planner
from bruhos.runtime import Runtime
from bruhos.schemas import SkillCall, Status
from bruhos.sim.kinematic import SimBody, World, WorldObject
from bruhos.skills import SkillContext, run_skill


def _two_balls():
    world = World(objects=[
        WorldObject("ball", "yellow", 0.12, 0.0),
        WorldObject("ball", "red", 0.06, 0.02),
    ])
    return SimBody(world)


def test_kick_refuses_when_a_different_ball_is_nearest_in_reach():
    body = _two_balls()
    out = run_skill(SkillContext(body), SkillCall("kick", {"foot": "right", "target": "yellow_ball"}))
    assert out.status is Status.FAILED
    assert body.world.events == []
    assert body.world.get("red_ball").x == 0.06
    assert body.world.get("yellow_ball").x == 0.12


def test_kick_named_ball_when_it_is_nearest_in_reach():
    world = World(objects=[
        WorldObject("ball", "yellow", 0.06, 0.0),
        WorldObject("ball", "red", 0.12, 0.02),
    ])
    body = SimBody(world)
    out = run_skill(SkillContext(body), SkillCall("kick", {"foot": "right", "target": "yellow_ball"}))
    assert out.status is Status.OK
    assert "kicked:yellow_ball" in world.events


def test_rules_kick_episode_does_not_succeed_by_kicking_the_wrong_ball():
    body = _two_balls()
    ep = Runtime(body, make_planner("rules")).run("Kick the yellow ball.")
    assert not ep.success
    assert not any(e.startswith("kicked:") for e in body.world.events)
    assert body.world.get("yellow_ball").x == 0.12
