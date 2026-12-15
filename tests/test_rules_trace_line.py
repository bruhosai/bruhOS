from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def test_trace_the_line_follows_it():
    obs = SimBody().observe()
    assert [c.skill for c in RulesPlanner().plan("trace the line", obs, [])] == ["follow_line"]
    assert RulesPlanner().plan("trace the red block", obs, []) == []
