from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def test_behold_regard_eyeball_look_at():
    obs = SimBody().observe()
    for verb in ("behold", "regard", "eyeball"):
        plan = RulesPlanner().plan(f"{verb} the red block", obs, [])
        assert [(c.skill, c.args) for c in plan] == [("look_at", {"target": "red_block"})]
