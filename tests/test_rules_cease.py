from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def test_cease_stops():
    obs = SimBody().observe()
    assert [c.skill for c in RulesPlanner().plan("cease", obs, [])] == ["stop"]
    assert RulesPlanner().plan("ceaseless", obs, []) == []
