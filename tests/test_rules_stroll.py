from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def test_stroll_to_a_target_walks_toward_it():
    obs = SimBody().observe()
    plan = RulesPlanner().plan("stroll to the red block", obs, [])
    assert [(c.skill, c.args.get("target")) for c in plan] == [("walk_toward", "red_block")]
    assert RulesPlanner().plan("stroll", obs, []) == []
