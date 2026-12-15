from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def test_say_hey_and_greetings_wave():
    obs = SimBody().observe()
    assert [c.skill for c in RulesPlanner().plan("say hey", obs, [])] == ["wave"]
    assert [c.skill for c in RulesPlanner().plan("greetings", obs, [])] == ["wave"]
