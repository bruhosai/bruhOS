from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def test_clutch_clasp_grip_seize_snatch_pick_up():
    obs = SimBody().observe()
    for verb in ("clutch", "clasp", "grip", "seize", "snatch", "grab"):
        plan = RulesPlanner().plan(f"{verb} the red block", obs, [])
        assert [(c.skill, c.args.get("target")) for c in plan] == [
            ("walk_toward", "red_block"),
            ("grab", None),
        ]
