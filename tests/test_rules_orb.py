from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def test_orb_is_the_ball():
    obs = SimBody().observe()
    plan = RulesPlanner().plan("grab the orb", obs, [])
    assert [(c.skill, c.args.get("target")) for c in plan] == [("walk_toward", "ball"), ("grab", None)]
    plan = RulesPlanner().plan("grab the ball", obs, [])
    assert [(c.skill, c.args.get("target")) for c in plan] == [("walk_toward", "ball"), ("grab", None)]
