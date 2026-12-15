from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def test_arise_stands_up():
    obs = SimBody().observe()
    assert [c.skill for c in RulesPlanner().plan("arise", obs, [])] == ["stand_up"]
    assert RulesPlanner().plan("arisen", obs, []) == []
