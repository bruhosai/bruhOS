"""A boolean is not a number for a numeric skill arg.

validate() coerced with int()/float(), so follow_line(steps=True) became
steps=1 and walk_toward(stop_distance_m=True) became 1.0 m instead of a
SkillError -- a malformed plan silently moved the robot.
"""

import pytest

from bruhos.schemas import SkillCall
from bruhos.skills import SkillError, validate


def test_bool_is_not_an_int_arg():
    with pytest.raises(SkillError):
        validate(SkillCall("follow_line", {"steps": True}))


def test_bool_is_not_a_float_arg():
    with pytest.raises(SkillError):
        validate(SkillCall("walk_toward", {"target": "box", "stop_distance_m": False}))


def test_plain_numbers_still_validate():
    assert validate(SkillCall("follow_line", {"steps": 3})).args == {"steps": 3}
    assert validate(SkillCall("walk_toward", {"target": "box", "stop_distance_m": 1})).args[
        "stop_distance_m"] == 1.0
