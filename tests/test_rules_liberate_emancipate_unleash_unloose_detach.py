from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def test_liberate_emancipate_unleash_unloose_detach_release():
    obs = SimBody().observe()
    for verb in ("liberate", "emancipate", "unleash", "unloose", "detach", "release"):
        plan = RulesPlanner().plan(f"{verb} the red block", obs, [])
        assert [c.skill for c in plan] == ["release"]
