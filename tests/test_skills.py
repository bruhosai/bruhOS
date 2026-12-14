import pytest

from bruhos.brain import parse_plan
from bruhos.brain.base import Planner
from bruhos.runtime import Runtime
from bruhos.schemas import SkillCall, parse_call
from bruhos.sim.kinematic import SimBody
from bruhos.skills import SKILLS, SkillError, catalog_hash, validate
from bruhos.skills.registry import positional_args

V01 = {"look_at", "detect", "walk_toward", "follow_line", "grab", "release", "kick", "wave", "stand_up", "stop"}


def test_whitelist_is_exactly_v01():
    assert set(SKILLS) == V01


def test_unregistered_skill_rejected():
    with pytest.raises(SkillError, match="unregistered"):
        validate(SkillCall("backflip"))


def test_bad_args_rejected():
    with pytest.raises(SkillError):
        validate(SkillCall("kick", {"foot": "middle"}))
    with pytest.raises(SkillError):
        validate(SkillCall("walk_toward", {}))
    with pytest.raises(SkillError):
        validate(SkillCall("wave", {"servo_7": 1500}))


def test_defaults_filled():
    assert validate(SkillCall("kick")).args == {"foot": "right"}
    assert validate(SkillCall("walk_toward", {"target": "box"})).args["stop_distance_m"] == 0.1


def test_shorthand_parse():
    pos = positional_args()
    assert parse_call("walk_toward(red_block)", pos) == SkillCall("walk_toward", {"target": "red_block"})
    assert parse_call("kick(foot=left)", pos) == SkillCall("kick", {"foot": "left"})
    assert parse_call("detect", pos) == SkillCall("detect", {})
    assert parse_call("walk_toward(red_block, stop_distance_m=0.2)", pos) == SkillCall(
        "walk_toward", {"target": "red_block", "stop_distance_m": 0.2}
    )
    assert parse_call("walk_toward(stop_distance_m=0.2, red_block)", pos) == SkillCall(
        "walk_toward", {"target": "red_block", "stop_distance_m": 0.2}
    )
    assert parse_call("walk_toward('red_block')", pos) == SkillCall("walk_toward", {"target": "red_block"})
    assert parse_call("detect(red_block)", pos) == SkillCall("detect", {"target": "red_block"})
    assert parse_call("follow_line(10)", pos) == SkillCall("follow_line", {"steps": 10})


@pytest.mark.parametrize("call", [
    "walk_toward(red_block, 0.2)",
    "kick(left, right)",
    "walk_toward(stop_distance_m=0.2, red_block, 0.5)",
])
def test_multiple_positional_args_rejected(call):
    pos = positional_args()
    with pytest.raises(ValueError, match="takes only one positional argument"):
        parse_call(call, pos)


@pytest.mark.parametrize("call", [
    "walk_toward(red_block, target=blue_block)",
    "walk_toward(target=blue_block, red_block)",
    "walk_toward(target=red_block, target=blue_block)",
])
def test_duplicate_arg_values_rejected(call):
    pos = positional_args()
    with pytest.raises(ValueError, match="multiple values for argument"):
        parse_call(call, pos)


@pytest.mark.parametrize("call", [
    "grab(red_block)",
    "wave(left)",
])
def test_positional_arg_on_zero_positional_skill_rejected(call):
    pos = positional_args()
    with pytest.raises(ValueError, match="takes no positional argument"):
        parse_call(call, pos)


@pytest.mark.parametrize("call", [
    "walk_toward(red_block,)",
    "walk_toward(,)",
    "walk_toward(=red_block)",
    "walk_toward(target=)",
    "walk_toward(red_block, , stop_distance_m=0.2)",
])
def test_malformed_arg_list_rejected(call):
    pos = positional_args()
    with pytest.raises(ValueError, match="cannot parse skill call"):
        parse_call(call, pos)


def test_runtime_rejects_multi_positional_shorthand_plan():
    class _ShorthandBrain(Planner):
        name = "shorthand"

        def plan(self, instruction, obs, catalog):
            return parse_plan(["kick(left, right)"])

    body = SimBody()
    ep = Runtime(body, _ShorthandBrain()).run("Kick with the left foot.")
    assert not ep.success
    assert ep.steps[0].kind == "rejected"
    assert ep.end_reason.startswith("plan rejected:")
    assert body.world.events == []


def test_catalog_hash_stable():
    assert catalog_hash() == catalog_hash()
    assert catalog_hash().startswith("sha256:")
