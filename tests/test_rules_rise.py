from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def test_rise_stands_up():
    obs = SimBody().observe()
    assert [c.skill for c in RulesPlanner().plan("rise", obs, [])] == ["stand_up"]
    assert [c.skill for c in RulesPlanner().plan("rise up", obs, [])] == ["stand_up"]
    assert RulesPlanner().plan("sunrise", obs, []) == []
