from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def test_spot_detects_the_target():
    obs = SimBody().observe()
    plan = RulesPlanner().plan("spot the red block", obs, [])
    assert [c.skill for c in plan] == ["detect"]
    assert plan[0].args["target"] == "red_block"
    assert RulesPlanner().plan("spot", obs, []) == []
