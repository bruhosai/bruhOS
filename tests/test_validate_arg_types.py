"""Malformed JSON arg types must be rejected at the whitelist, not coerced into motion.

Reproduced on base: ``follow_line(steps=True)`` validated to ``steps=1``,
``follow_line(steps=1.9)`` truncated to ``steps=1``,
``walk_toward(stop_distance_m=True)`` became ``1.0``, and a non-string
``target`` (``None``, ``123``, ``{"x": 1}``) was stringified, so the robot
scanned a full revolution for an object literally named ``"None"``/``"123"``
instead of the plan being rejected before the body ever sees it.
"""

import pytest

from bruhos.schemas import SkillCall
from bruhos.skills import SkillError, validate


@pytest.mark.parametrize("call", [
    SkillCall("follow_line", {"steps": True}),
    SkillCall("follow_line", {"steps": 1.9}),
    SkillCall("walk_toward", {"target": "box", "stop_distance_m": True}),
    SkillCall("walk_toward", {"target": None}),
    SkillCall("walk_toward", {"target": 123}),
    SkillCall("detect", {"target": {"x": 1}}),
    SkillCall("kick", {"foot": 1}),
])
def test_malformed_arg_types_are_rejected(call):
    with pytest.raises(SkillError):
        validate(call)


def test_well_typed_args_still_validate():
    assert validate(SkillCall("follow_line", {"steps": 20})).args["steps"] == 20
    assert validate(SkillCall("follow_line", {"steps": 20.0})).args["steps"] == 20
    assert validate(SkillCall("walk_toward", {"target": "box",
                                              "stop_distance_m": 0.2})).args["target"] == "box"
    assert validate(SkillCall("kick", {"foot": "left"})).args["foot"] == "left"
