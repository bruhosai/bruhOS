from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def test_say_howdy_waves():
    obs = SimBody().observe()
    assert [c.skill for c in RulesPlanner().plan("say howdy", obs, [])] == ["wave"]
    assert [c.skill for c in RulesPlanner().plan("howdy", obs, [])] == ["wave"]
