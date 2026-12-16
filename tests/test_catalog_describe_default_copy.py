"""describe() must not hand out the spec's live mutable Arg default."""

from bruhos.skills.registry import Arg, SkillSpec


def test_describe_copies_mutable_default():
    spec = SkillSpec("probe", "Probe.", {"targets": Arg(list, default=["box"])})
    described = spec.describe()
    described["args"]["targets"]["default"].append("ball")
    assert spec.args["targets"].default == ["box"]
    assert spec.describe()["args"]["targets"]["default"] == ["box"]


def test_describe_keeps_scalar_default():
    spec = SkillSpec("probe", "Probe.", {"distance": Arg(float, default=0.1)})
    assert spec.describe()["args"]["distance"]["default"] == 0.1
