from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def test_beige_target_keeps_its_color():
    obs = SimBody().observe()
    plan = RulesPlanner().plan("grab the beige block", obs, [])
    assert [(c.skill, c.args.get("target")) for c in plan] == [("walk_toward", "beige_block"), ("grab", None)]
    plan = RulesPlanner().plan("grab the red block", obs, [])
    assert [(c.skill, c.args.get("target")) for c in plan] == [("walk_toward", "red_block"), ("grab", None)]
