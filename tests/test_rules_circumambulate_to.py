from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def test_circumambulate_to_walks_toward():
    obs = SimBody().observe()
    plan = RulesPlanner().plan("circumambulate to the red block", obs, [])
    assert [(c.skill, c.args.get("target")) for c in plan] == [("walk_toward", "red_block")]
    plan = RulesPlanner().plan("walk to the red block", obs, [])
    assert [(c.skill, c.args.get("target")) for c in plan] == [("walk_toward", "red_block")]
