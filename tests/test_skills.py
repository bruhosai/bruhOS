import pytest

from bruhos.schemas import Detection, Observation, SkillCall, parse_call
from bruhos.skills import SKILLS, SkillError, catalog_hash, validate
from bruhos.skills.registry import positional_args

V01 = {"look_at", "detect", "walk_toward", "follow_line", "grab", "release", "kick", "wave", "stand_up", "stop"}


def test_whitelist_is_exactly_v01():
    assert set(SKILLS) == V01


def test_unregistered_skill_rejected():
    with pytest.raises(SkillError, match="unregistered"):
        validate(SkillCall("backflip"))


def test_bad_args_rejected():
    with pytest.raises(SkillError):
        validate(SkillCall("kick", {"foot": "middle"}))
    with pytest.raises(SkillError):
        validate(SkillCall("walk_toward", {}))
    with pytest.raises(SkillError):
        validate(SkillCall("wave", {"servo_7": 1500}))


def test_defaults_filled():
    assert validate(SkillCall("kick")).args == {"foot": "right"}
    assert validate(SkillCall("walk_toward", {"target": "box"})).args["stop_distance_m"] == 0.1


def test_shorthand_parse():
    pos = positional_args()
    assert parse_call("walk_toward(red_block)", pos) == SkillCall("walk_toward", {"target": "red_block"})
    assert parse_call("kick(foot=left)", pos) == SkillCall("kick", {"foot": "left"})
    assert parse_call("detect", pos) == SkillCall("detect", {})


def test_catalog_hash_stable():
    assert catalog_hash() == catalog_hash()
    assert catalog_hash().startswith("sha256:")


def test_find_prefers_confident_detection_over_nearer_phantom():
    obs = Observation(t=0.0, frame=1, objects=[
        Detection("block", "red", bearing_deg=0.0, distance_m=0.2, confidence=0.01),
        Detection("block", "red", bearing_deg=5.0, distance_m=0.3, confidence=1.0),
    ])
    assert obs.find("red_block").distance_m == 0.3


def test_find_still_prefers_nearer_at_equal_confidence():
    obs = Observation(t=0.0, frame=1, objects=[
        Detection("block", "red", bearing_deg=0.0, distance_m=0.5, confidence=0.9),
        Detection("block", "red", bearing_deg=5.0, distance_m=0.3, confidence=0.9),
    ])
    assert obs.find("red_block").distance_m == 0.3
