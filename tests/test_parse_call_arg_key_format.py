import pytest

from bruhos.schemas import SkillCall, parse_call
from bruhos.skills import validate

POS = {"walk_toward": "target", "kick": "foot"}


def test_arg_key_case_and_hyphens_normalize_to_catalog_names():
    assert parse_call("walk_toward(Target=red_block, Stop-Distance-M=0.2)", POS) == \
        SkillCall("walk_toward", {"target": "red_block", "stop_distance_m": 0.2})
    assert validate(parse_call("kick(Foot=left)", POS)).args == {"foot": "left"}


def test_quoted_arg_key_normalizes():
    assert parse_call('walk_toward("target"=red_block)', POS).args == {"target": "red_block"}


def test_same_arg_in_two_formats_is_a_duplicate():
    with pytest.raises(ValueError, match="given twice"):
        parse_call("kick(foot=left, Foot=right)", POS)


def test_canonical_keys_unchanged():
    assert parse_call("walk_toward(red_block, stop_distance_m=0.2)", POS) == \
        SkillCall("walk_toward", {"target": "red_block", "stop_distance_m": 0.2})
