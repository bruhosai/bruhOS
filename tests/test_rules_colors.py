from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def test_teal_cyan_magenta_stay_in_the_target():
    obs = SimBody().observe()
    for color in ("teal", "cyan", "magenta"):
        plan = RulesPlanner().plan(f"grab the {color} block", obs, [])
        assert plan[0].args["target"] == f"{color}_block"
