from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def test_let_it_go_releases():
    obs = SimBody().observe()
    assert [c.skill for c in RulesPlanner().plan("let it go", obs, [])] == ["release"]
