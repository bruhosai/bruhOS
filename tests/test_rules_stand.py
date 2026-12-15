from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def test_bare_stand_stands_up_and_stand_still_stops():
    obs = SimBody().observe()
    assert [c.skill for c in RulesPlanner().plan("stand", obs, [])] == ["stand_up"]
    assert [c.skill for c in RulesPlanner().plan("stand still", obs, [])] == ["stop"]
