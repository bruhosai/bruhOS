import pytest

from bruhos.schemas import SkillCall
from bruhos.skills import SKILLS, SkillError, validate
from bruhos.skills.registry import Arg, SkillSpec, skill


def test_spec_rejects_non_arg_arg_values():
    with pytest.raises(SkillError, match="must map a string name to an Arg"):
        SkillSpec("bogus", "x", {"n": "int"})


def test_spec_rejects_non_mapping_args_and_non_string_arg_names():
    with pytest.raises(SkillError, match="args must be a mapping"):
        SkillSpec("bogus", "x", [("n", Arg(int))])
    with pytest.raises(SkillError, match="must map a string name to an Arg"):
        SkillSpec("bogus", "x", {1: Arg(int)})


def test_skill_decorator_rejects_non_spec():
    with pytest.raises(SkillError, match="needs a SkillSpec"):
        skill("wave2")


def test_skill_decorator_rejects_non_callable_impl_without_registering():
    with pytest.raises(SkillError, match="not callable"):
        skill(SkillSpec("bogus_impl", "x"))(None)
    assert "bogus_impl" not in SKILLS
    with pytest.raises(SkillError, match="unregistered"):
        validate(SkillCall("bogus_impl"))


def test_valid_registration_still_works():
    from bruhos.skills.registry import _IMPL

    @skill(SkillSpec("registration_probe", "x", {"n": Arg(int, default=1)}))
    def probe(ctx, args):
        return None

    try:
        assert validate(SkillCall("registration_probe")).args == {"n": 1}
    finally:
        SKILLS.pop("registration_probe", None)
        _IMPL.pop("registration_probe", None)
