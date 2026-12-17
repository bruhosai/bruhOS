from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def test_march_stride_stroll_saunter_promenade_to_walk_toward():
    obs = SimBody().observe()
    for verb in ("march", "stride", "stroll", "saunter", "promenade", "walk"):
        plan = RulesPlanner().plan(f"{verb} to the red block", obs, [])
        assert [(c.skill, c.args.get("target")) for c in plan] == [("walk_toward", "red_block")]
