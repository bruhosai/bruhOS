from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def test_gaze_looks_at_the_target():
    obs = SimBody().observe()
    plan = RulesPlanner().plan("gaze at the red block", obs, [])
    assert [c.skill for c in plan] == ["look_at"]
    assert plan[0].args["target"] == "red_block"
    assert RulesPlanner().plan("gaze", obs, []) == []
