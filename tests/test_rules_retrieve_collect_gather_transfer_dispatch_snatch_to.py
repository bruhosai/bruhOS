from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def test_retrieve_collect_gather_transfer_dispatch_snatch_to_walk_toward():
    obs = SimBody().observe()
    plan = RulesPlanner().plan("retrieve to the red block", obs, [])
    assert [(c.skill, c.args.get("target")) for c in plan] == [("walk_toward", "red_block")]
    plan = RulesPlanner().plan("collect to the red block", obs, [])
    assert [(c.skill, c.args.get("target")) for c in plan] == [("walk_toward", "red_block")]
    plan = RulesPlanner().plan("gather to the red block", obs, [])
    assert [(c.skill, c.args.get("target")) for c in plan] == [("walk_toward", "red_block")]
    plan = RulesPlanner().plan("transfer to the red block", obs, [])
    assert [(c.skill, c.args.get("target")) for c in plan] == [("walk_toward", "red_block")]
    plan = RulesPlanner().plan("dispatch to the red block", obs, [])
    assert [(c.skill, c.args.get("target")) for c in plan] == [("walk_toward", "red_block")]
    plan = RulesPlanner().plan("snatch to the red block", obs, [])
    assert [(c.skill, c.args.get("target")) for c in plan] == [("walk_toward", "red_block")]
    plan = RulesPlanner().plan("walk to the red block", obs, [])
    assert [(c.skill, c.args.get("target")) for c in plan] == [("walk_toward", "red_block")]
