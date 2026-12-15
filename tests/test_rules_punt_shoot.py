from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def test_punt_and_shoot_the_ball_kick_it():
    obs = SimBody().observe()
    for verb in ("punt", "shoot"):
        plan = RulesPlanner().plan(f"{verb} the ball", obs, [])
        assert [c.skill for c in plan] == ["walk_toward", "kick"]
        assert plan[0].args["target"] == "ball"
    assert RulesPlanner().plan("shoot", obs, []) == []
