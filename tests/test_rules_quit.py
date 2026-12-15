from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def test_quit_stops():
    obs = SimBody().observe()
    assert [c.skill for c in RulesPlanner().plan("quit", obs, [])] == ["stop"]
    assert [c.skill for c in RulesPlanner().plan("quit it", obs, [])] == ["stop"]
