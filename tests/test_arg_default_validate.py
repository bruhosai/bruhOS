import math

import pytest

from bruhos.schemas import SkillCall
from bruhos.skills import SKILLS, SkillError, validate
from bruhos.skills.registry import Arg, SkillSpec


def _register(monkeypatch, arg):
    monkeypatch.setitem(
        SKILLS, "probe_default", SkillSpec("probe_default", "probe", {"value": arg})
    )


@pytest.mark.parametrize(
    "arg",
    [
        Arg(int, default=-5, minimum=0),
        Arg(str, default="middle", choices=("left", "right")),
        Arg(float, default=math.nan),
        Arg(int, default="abc"),
    ],
)
def test_invalid_default_is_rejected_like_a_supplied_value(monkeypatch, arg):
    _register(monkeypatch, arg)
    with pytest.raises(SkillError):
        validate(SkillCall("probe_default"))


def test_default_is_coerced_like_a_supplied_value(monkeypatch):
    _register(monkeypatch, Arg(float, default=1))
    value = validate(SkillCall("probe_default")).args["value"]
    assert value == 1.0
    assert isinstance(value, float)


def test_valid_default_still_filled(monkeypatch):
    _register(monkeypatch, Arg(int, default=3, minimum=0))
    assert validate(SkillCall("probe_default")).args == {"value": 3}
