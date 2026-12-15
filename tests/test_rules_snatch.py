from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def test_snatch_grabs_the_target():
    obs = SimBody().observe()
    plan = RulesPlanner().plan("snatch the red block", obs, [])
    assert [c.skill for c in plan] == ["walk_toward", "grab"]
    assert plan[0].args["target"] == "red_block"
    assert RulesPlanner().plan("snatch", obs, []) == []
