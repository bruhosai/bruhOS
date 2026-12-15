from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def test_boot_the_ball_kicks_it():
    obs = SimBody().observe()
    plan = RulesPlanner().plan("boot the ball", obs, [])
    assert [c.skill for c in plan] == ["walk_toward", "kick"]
    assert plan[1].args["foot"] == "right"
    plan = RulesPlanner().plan("boot the ball with your left foot", obs, [])
    assert plan[1].args["foot"] == "left"
