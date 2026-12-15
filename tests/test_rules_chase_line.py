from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def test_chase_the_line_follows_it():
    obs = SimBody().observe()
    assert [c.skill for c in RulesPlanner().plan("chase the line", obs, [])] == ["follow_line"]
    assert [c.skill for c in RulesPlanner().plan("follow the line", obs, [])] == ["follow_line"]
    assert RulesPlanner().plan("chase", obs, []) == []
