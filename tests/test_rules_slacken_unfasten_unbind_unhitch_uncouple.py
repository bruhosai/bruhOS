from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def test_slacken_unfasten_unbind_unhitch_uncouple_release():
    obs = SimBody().observe()
    for verb in ("slacken", "unfasten", "unbind", "unhitch", "uncouple", "release"):
        plan = RulesPlanner().plan(f"{verb} the red block", obs, [])
        assert [c.skill for c in plan] == ["release"]
