from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def test_orchid_target_keeps_its_color():
    obs = SimBody().observe()
    plan = RulesPlanner().plan("grab the orchid block", obs, [])
    assert [(c.skill, c.args.get("target")) for c in plan] == [("walk_toward", "orchid_block"), ("grab", None)]
    plan = RulesPlanner().plan("grab the red block", obs, [])
    assert [(c.skill, c.args.get("target")) for c in plan] == [("walk_toward", "red_block"), ("grab", None)]
