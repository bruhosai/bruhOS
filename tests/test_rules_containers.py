from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def test_crate_carton_bucket_read_as_the_box():
    obs = SimBody().observe()
    for word in ("crate", "carton", "bucket"):
        plan = RulesPlanner().plan(f"put the red block in the {word}", obs, [])
        assert [c.skill for c in plan] == ["detect", "walk_toward", "grab", "walk_toward", "release"]
        assert plan[0].args["target"] == "red_block"
        assert plan[3].args["target"] == "box"
