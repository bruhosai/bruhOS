from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def test_stay_put_stops():
    obs = SimBody().observe()
    assert [c.skill for c in RulesPlanner().plan("stay put", obs, [])] == ["stop"]
    assert RulesPlanner().plan("stay", obs, []) == []
