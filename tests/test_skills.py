import math

import pytest

from bruhos.schemas import SkillCall, parse_call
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


def test_grab_prefers_centred_object_at_equal_distance():
    # Two blocks at exactly the same distance: the edge-of-cone one is first
    # in the scene list, the centred one second. Observation.find ranks the
    # centred one first, so the hand must grab that one too.
    from bruhos.sim.kinematic import SimBody, World, WorldObject

    edge = WorldObject("block", "red",
                       0.1 * math.cos(math.radians(19)), 0.1 * math.sin(math.radians(19)))
    centre = WorldObject("block", "blue", 0.1, 0.0)
    body = SimBody(World(objects=[edge, centre]))
    assert body.observe().find("block").name == "blue_block"
    assert body.act("grab")
    assert body.world.holding is centre
