from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def test_minuet_gavotte_jig_hornpipe_quadrille_polonaise_to_walk_toward():
    obs = SimBody().observe()
    plan = RulesPlanner().plan("minuet to the red block", obs, [])
    assert [(c.skill, c.args.get("target")) for c in plan] == [("walk_toward", "red_block")]
    plan = RulesPlanner().plan("gavotte to the red block", obs, [])
    assert [(c.skill, c.args.get("target")) for c in plan] == [("walk_toward", "red_block")]
    plan = RulesPlanner().plan("jig to the red block", obs, [])
    assert [(c.skill, c.args.get("target")) for c in plan] == [("walk_toward", "red_block")]
    plan = RulesPlanner().plan("hornpipe to the red block", obs, [])
    assert [(c.skill, c.args.get("target")) for c in plan] == [("walk_toward", "red_block")]
    plan = RulesPlanner().plan("quadrille to the red block", obs, [])
    assert [(c.skill, c.args.get("target")) for c in plan] == [("walk_toward", "red_block")]
    plan = RulesPlanner().plan("polonaise to the red block", obs, [])
    assert [(c.skill, c.args.get("target")) for c in plan] == [("walk_toward", "red_block")]
    plan = RulesPlanner().plan("walk to the red block", obs, [])
    assert [(c.skill, c.args.get("target")) for c in plan] == [("walk_toward", "red_block")]
