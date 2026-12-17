from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def test_desist_discontinue_terminate_stop():
    obs = SimBody().observe()
    for verb in ("desist", "discontinue", "terminate", "stop"):
        plan = RulesPlanner().plan(verb, obs, [])
        assert [c.skill for c in plan] == ["stop"]
