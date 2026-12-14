"""A bool skill arg must not read the string "false" as True.

``validate()`` coerced every arg with ``a.type(v)``, and ``bool("false")`` is
True, so the shorthand form ``probe_bool(flag=false)`` (which ``parse_call``
hands over as the string "false") validated as flag=True -- the opposite of
what the brain sent. Bool is a supported arg type: the LFM plan schema maps
it to JSON boolean.
"""

import pytest

from bruhos.schemas import SkillCall, parse_call
from bruhos.skills import SKILLS, SkillError, validate
from bruhos.skills.registry import Arg, SkillSpec


@pytest.fixture
def probe(monkeypatch):
    monkeypatch.setitem(SKILLS, "probe_bool",
                        SkillSpec("probe_bool", "test-only", {"flag": Arg(bool, required=True)}))


def test_bool_arg_false_string_is_false(probe):
    assert validate(SkillCall("probe_bool", {"flag": "false"})).args == {"flag": False}
    assert validate(parse_call("probe_bool(flag=false)")).args == {"flag": False}
    assert validate(SkillCall("probe_bool", {"flag": "true"})).args == {"flag": True}
    assert validate(SkillCall("probe_bool", {"flag": False})).args == {"flag": False}
    assert validate(SkillCall("probe_bool", {"flag": True})).args == {"flag": True}


@pytest.mark.parametrize("bad", ["yes", "", 0, 1, None, []])
def test_bool_arg_rejects_non_boolean_values(probe, bad):
    with pytest.raises(SkillError, match="expected bool"):
        validate(SkillCall("probe_bool", {"flag": bad}))
