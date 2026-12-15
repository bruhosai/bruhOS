"""An Arg spec validate() cannot enforce as written is rejected at construction.

Hand-traced on base: ``Arg(str, choices="left")`` turned validate()'s
membership test into a substring test, so ``foot="l"`` (and ``foot=""``)
passed the whitelist; ``Arg(str, minimum=1)`` made validate() raise a bare
TypeError (``"box" < 1``) instead of SkillError; ``Arg(int, choices=("1",))``
advertised a choice the coerced int could never equal; and a required arg
with a default still rejected every call that omitted it.
"""

import pytest

from bruhos.schemas import SkillCall
from bruhos.skills import validate
from bruhos.skills.registry import Arg


@pytest.mark.parametrize("make", [
    lambda: Arg(str, choices="left"),          # substring membership, not a choice set
    lambda: Arg(str, choices=["left"]),        # annotation is tuple; a list aliases the caller
    lambda: Arg(int, choices=("1", "2")),      # coerced int never equals a str choice
    lambda: Arg(str, choices=(1,)),            # coerced str never equals an int choice
    lambda: Arg(bool, choices=(1, 0)),         # catalog would advertise ints for a bool arg
    lambda: Arg(int, choices=(True,)),         # bool is not an int choice
    lambda: Arg(str, minimum=1),               # validate() would raise TypeError, not SkillError
    lambda: Arg(bool, minimum=0),              # a numeric bound on a bool arg is meaningless
    lambda: Arg(int, minimum="1"),             # validate() would compare int < str
    lambda: Arg("int"),                        # describe() needs type.__name__
    lambda: Arg(None),
    lambda: Arg(str, required="false"),        # truthy string would make the arg required
    lambda: Arg(str, required=True, default="box"),  # default is unreachable when required
])
def test_unenforceable_arg_spec_is_rejected(make):
    with pytest.raises(ValueError):
        make()


def test_enforceable_arg_specs_still_construct():
    Arg(str, choices=("left", "right"))
    Arg(bool, choices=(True, False))
    Arg(float, choices=(1, 2), minimum=0)      # int choices match the coerced float
    Arg(int, minimum=0)
    Arg(str, required=True)
    Arg(float, default=0.1, minimum=0.0)


def test_builtin_specs_still_validate():
    assert validate(SkillCall("kick", {"foot": "left"})).args["foot"] == "left"
    assert validate(SkillCall("walk_toward", {"target": "box"})).args["stop_distance_m"] == 0.1
