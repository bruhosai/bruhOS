"""Regression tests for SkillSpec.describe() and lfm3_omni.plan_schema() propagating Arg.minimum."""

from bruhos.brain.adapters.lfm3_omni import plan_schema
from bruhos.skills.registry import CATALOG


def test_plan_schema_includes_arg_minimum_bounds():
    schema = plan_schema(CATALOG)
    by_skill = {c["properties"]["skill"]["const"]: c["properties"]["args"]["properties"]
                for c in schema["properties"]["plan"]["items"]["anyOf"]}
    assert by_skill["walk_toward"]["stop_distance_m"].get("minimum") == 0.0
    assert by_skill["follow_line"]["steps"].get("minimum") == 0


if __name__ == "__main__":
    test_plan_schema_includes_arg_minimum_bounds()
    print("B6_TEST_PASS")
