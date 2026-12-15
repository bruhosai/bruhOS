from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def test_gold_silver_violet_stay_in_the_target():
    obs = SimBody().observe()
    for color in ("gold", "silver", "violet"):
        plan = RulesPlanner().plan(f"grab the {color} block", obs, [])
        assert plan[0].args["target"] == f"{color}_block"
