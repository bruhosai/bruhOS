from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def test_capture_acquire_obtain_procure_secure_pick_up():
    obs = SimBody().observe()
    for verb in ("capture", "acquire", "obtain", "procure", "secure", "grab"):
        plan = RulesPlanner().plan(f"{verb} the red block", obs, [])
        assert [(c.skill, c.args.get("target")) for c in plan] == [
            ("walk_toward", "red_block"),
            ("grab", None),
        ]
