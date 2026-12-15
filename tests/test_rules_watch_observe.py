from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def test_watch_and_observe_look_at_the_target():
    obs = SimBody().observe()
    plan = RulesPlanner().plan("watch the red block", obs, [])
    assert [c.skill for c in plan] == ["look_at"]
    assert plan[0].args["target"] == "red_block"
    plan = RulesPlanner().plan("observe the ball", obs, [])
    assert [c.skill for c in plan] == ["look_at"]
    assert plan[0].args["target"] == "ball"
