from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def test_turquoise_target_keeps_its_color():
    obs = SimBody().observe()
    plan = RulesPlanner().plan("grab the turquoise block", obs, [])
    assert [(c.skill, c.args.get("target")) for c in plan] == [("walk_toward", "turquoise_block"), ("grab", None)]
    plan = RulesPlanner().plan("grab the red block", obs, [])
    assert [(c.skill, c.args.get("target")) for c in plan] == [("walk_toward", "red_block"), ("grab", None)]
