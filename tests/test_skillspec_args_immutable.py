import pytest

from bruhos.skills.registry import Arg, SkillSpec


def test_skillspec_args_ignore_caller_mutation() -> None:
    args = {"target": Arg(str, required=True)}
    spec = SkillSpec("probe", "Probe skill.", args)
    args["evil"] = Arg(str)
    assert set(spec.args) == {"target"}
    assert set(spec.describe()["args"]) == {"target"}


def test_skillspec_args_are_immutable() -> None:
    spec = SkillSpec("probe", "Probe skill.", {"target": Arg(str)})
    with pytest.raises(TypeError):
        spec.args["evil"] = Arg(str)  # type: ignore[index]
