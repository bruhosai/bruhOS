"""A mutable Arg default must not be shared between validated calls or catalog readers."""

from bruhos.schemas import SkillCall
from bruhos.skills import registry
from bruhos.skills.registry import Arg, SkillSpec, validate


def _spec(monkeypatch):
    spec = SkillSpec("tmp_collect", "test-only", {"targets": Arg(list, default=["box"])})
    monkeypatch.setitem(registry.SKILLS, "tmp_collect", spec)
    return spec


def test_validate_hands_out_a_copy_of_a_mutable_default(monkeypatch):
    _spec(monkeypatch)
    first = validate(SkillCall("tmp_collect"))
    first.args["targets"].append("red_block")
    second = validate(SkillCall("tmp_collect"))
    assert second.args["targets"] == ["box"]


def test_describe_hands_out_a_copy_of_a_mutable_default(monkeypatch):
    spec = _spec(monkeypatch)
    spec.describe()["args"]["targets"]["default"].append("red_block")
    assert validate(SkillCall("tmp_collect")).args["targets"] == ["box"]
