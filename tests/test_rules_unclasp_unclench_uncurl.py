from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def test_unclasp_unclench_uncurl_release():
    obs = SimBody().observe()
    for phrase in ("unclasp the red block", "unclench your hand", "uncurl your hand", "release the red block"):
        plan = RulesPlanner().plan(phrase, obs, [])
        assert [c.skill for c in plan] == ["release"]
