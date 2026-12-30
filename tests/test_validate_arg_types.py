"""Wrong-typed JSON args must be rejected, not silently coerced into motion.

A brain emitting ``steps: true`` or ``target: ["box"]`` has produced a
malformed plan; coercing it (True -> 1 step, ["box"] -> the literal target
"['box']", 2.9 -> 2 steps) executes something the planner never asked for
instead of rejecting the plan for a replan.
"""

import pytest

from bruhos.schemas import SkillCall
from bruhos.skills import SkillError, validate


@pytest.mark.parametrize("call", [
    SkillCall("follow_line", {"steps": True}),
    SkillCall("follow_line", {"steps": 2.9}),
    SkillCall("walk_toward", {"target": "box", "stop_distance_m": True}),
    SkillCall("walk_toward", {"target": ["box"]}),
    SkillCall("walk_toward", {"target": True}),
    SkillCall("kick", {"foot": 1}),
])
def test_wrong_typed_args_are_rejected(call):
    with pytest.raises(SkillError):
        validate(call)


def test_correctly_typed_args_still_validate():
    assert validate(SkillCall("follow_line", {"steps": 20})).args["steps"] == 20
    assert validate(SkillCall("follow_line", {"steps": 20.0})).args["steps"] == 20
    assert validate(SkillCall("walk_toward", {"target": "box",
                                              "stop_distance_m": 0.25})).args["stop_distance_m"] == 0.25
    assert validate(SkillCall("kick", {"foot": "left"})).args["foot"] == "left"


@pytest.mark.parametrize("call", [
    SkillCall("follow_line", {"steps": "20"}),
    SkillCall("follow_line", {"steps": " 5 "}),
    SkillCall("walk_toward", {"target": "box", "stop_distance_m": "0.25"}),
    SkillCall("follow_line", {"steps": float("nan")}),
    SkillCall("follow_line", {"steps": float("inf")}),
    SkillCall("follow_line", {"steps": 1e30}),
])
def test_stringified_and_nonfinite_numeric_args_are_rejected(call):
    with pytest.raises(SkillError):
        validate(call)


def test_bool_arg_rejects_stringified_bool():
    from bruhos.skills.registry import SKILLS, Arg, SkillSpec

    SKILLS["_test_bool"] = SkillSpec("_test_bool", "test", {"flag": Arg(bool, required=True)})
    try:
        with pytest.raises(SkillError):
            validate(SkillCall("_test_bool", {"flag": "false"}))
        assert validate(SkillCall("_test_bool", {"flag": False})).args["flag"] is False
    finally:
        del SKILLS["_test_bool"]
