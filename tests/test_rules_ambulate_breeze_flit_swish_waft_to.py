from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def test_ambulate_breeze_flit_swish_waft_to_walk_toward():
    obs = SimBody().observe()
    for verb in ("ambulate", "breeze", "flit", "swish", "waft", "walk"):
        plan = RulesPlanner().plan(f"{verb} to the red block", obs, [])
        assert [(c.skill, c.args.get("target")) for c in plan] == [("walk_toward", "red_block")]
