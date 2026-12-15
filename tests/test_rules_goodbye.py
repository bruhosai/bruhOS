from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def test_say_goodbye_waves():
    obs = SimBody().observe()
    assert [c.skill for c in RulesPlanner().plan("say goodbye", obs, [])] == ["wave"]
    assert [c.skill for c in RulesPlanner().plan("say bye", obs, [])] == ["wave"]
