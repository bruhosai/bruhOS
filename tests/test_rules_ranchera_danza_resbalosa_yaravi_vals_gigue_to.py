from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def test_ranchera_danza_resbalosa_yaravi_vals_gigue_to_walk_toward():
    obs = SimBody().observe()
    plan = RulesPlanner().plan("ranchera to the red block", obs, [])
    assert [(c.skill, c.args.get("target")) for c in plan] == [("walk_toward", "red_block")]
    plan = RulesPlanner().plan("danza to the red block", obs, [])
    assert [(c.skill, c.args.get("target")) for c in plan] == [("walk_toward", "red_block")]
    plan = RulesPlanner().plan("resbalosa to the red block", obs, [])
    assert [(c.skill, c.args.get("target")) for c in plan] == [("walk_toward", "red_block")]
    plan = RulesPlanner().plan("yaravi to the red block", obs, [])
    assert [(c.skill, c.args.get("target")) for c in plan] == [("walk_toward", "red_block")]
    plan = RulesPlanner().plan("vals to the red block", obs, [])
    assert [(c.skill, c.args.get("target")) for c in plan] == [("walk_toward", "red_block")]
    plan = RulesPlanner().plan("gigue to the red block", obs, [])
    assert [(c.skill, c.args.get("target")) for c in plan] == [("walk_toward", "red_block")]
    plan = RulesPlanner().plan("walk to the red block", obs, [])
    assert [(c.skill, c.args.get("target")) for c in plan] == [("walk_toward", "red_block")]
