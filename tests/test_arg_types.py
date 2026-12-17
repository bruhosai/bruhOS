"""Brain-supplied arg values of the wrong JSON type must be rejected, not coerced.

Failing-test-first for a reproduced defect: on base, ``validate`` stringified
whatever it was handed, so ``walk_toward(target=None)`` became a scan for an
object literally named ``"None"``, ``follow_line(steps=2.9)`` silently
truncated to 2 steps, and ``steps=True`` / ``stop_distance_m=True`` became 1.
A malformed plan must be rejected before it reaches the body, not executed
against a target the brain never named.
"""

import pytest

from bruhos.schemas import SkillCall
from bruhos.skills import SkillError, validate


@pytest.mark.parametrize("call", [
    SkillCall("walk_toward", {"target": None}),
    SkillCall("detect", {"target": ["red_block"]}),
    SkillCall("look_at", {"target": 123}),
    SkillCall("follow_line", {"steps": 2.9}),
    SkillCall("follow_line", {"steps": True}),
    SkillCall("walk_toward", {"target": "box", "stop_distance_m": True}),
])
def test_validate_rejects_wrong_typed_args(call):
    with pytest.raises(SkillError):
        validate(call)


def test_well_typed_args_still_validate():
    assert validate(SkillCall("walk_toward", {"target": "box"})).args["target"] == "box"
    assert validate(SkillCall("follow_line", {"steps": 20})).args["steps"] == 20
    assert validate(SkillCall("follow_line", {"steps": 20.0})).args["steps"] == 20
    assert validate(SkillCall("kick", {"foot": "left"})).args["foot"] == "left"
