from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def test_commandeer_confiscate_impound_requisition_annex_pick_up():
    obs = SimBody().observe()
    for verb in ("commandeer", "confiscate", "impound", "requisition", "annex", "grab"):
        plan = RulesPlanner().plan(f"{verb} the red block", obs, [])
        assert [(c.skill, c.args.get("target")) for c in plan] == [
            ("walk_toward", "red_block"),
            ("grab", None),
        ]
