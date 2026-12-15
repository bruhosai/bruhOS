from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def test_hold_still_stops():
    obs = SimBody().observe()
    assert [c.skill for c in RulesPlanner().plan("hold still", obs, [])] == ["stop"]
    plan = RulesPlanner().plan("hold the red block", obs, [])
    assert [c.skill for c in plan] == ["walk_toward", "grab"]
