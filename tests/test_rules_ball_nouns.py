from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def test_sphere_and_basketball_read_as_the_ball():
    obs = SimBody().observe()
    plan = RulesPlanner().plan("grab the red sphere", obs, [])
    assert [c.skill for c in plan] == ["walk_toward", "grab"]
    assert plan[0].args["target"] == "red_ball"
    plan = RulesPlanner().plan("kick the basketball", obs, [])
    assert [c.skill for c in plan] == ["walk_toward", "kick"]
    assert plan[0].args["target"] == "ball"
