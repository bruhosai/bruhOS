from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def test_relinquish_unhand_surrender_release():
    obs = SimBody().observe()
    for verb in ("relinquish", "unhand", "surrender", "release"):
        plan = RulesPlanner().plan(f"{verb} the red block", obs, [])
        assert [c.skill for c in plan] == ["release"]
