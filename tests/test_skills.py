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


def test_shorthand_rejects_extra_positional():
    """A second bare value used to silently overwrite the first: walk_toward(red_block, 0.2)
    parsed to target='0.2', so the robot searched for an object literally named '0.2' and the
    plan failed after a full scan. Extra values must be named explicitly or the plan is rejected.
    """
    pos = positional_args()
    assert parse_call("walk_toward(red_block, stop_distance_m=0.2)", pos) == \
        SkillCall("walk_toward", {"target": "red_block", "stop_distance_m": 0.2})
    with pytest.raises(ValueError, match="one positional"):
        parse_call("walk_toward(red_block, 0.2)", pos)
    with pytest.raises(ValueError, match="one positional"):
        parse_call("follow_line(10, 20)", pos)


def test_shorthand_rejects_duplicate_arg():
    pos = positional_args()
    with pytest.raises(ValueError, match="twice"):
        parse_call("walk_toward(red_block, target=box)", pos)
    with pytest.raises(ValueError, match="twice"):
        parse_call("kick(foot=left, foot=right)", pos)


def test_catalog_hash_stable():
    assert catalog_hash() == catalog_hash()
    assert catalog_hash().startswith("sha256:")


class _CoarseTurnBody:
    """Body whose smallest turn is coarser than the aim tolerances (calibrated hardware)."""

    name = "coarse"

    def __init__(self, bearing: float, turn_step_deg: float = 20.0, distance_m: float = 1.0):
        self.turn_step_deg = turn_step_deg
        self.bearing = bearing
        self.distance_m = distance_m
        self.turns = 0
        self.forwards = 0

    def observe(self):
        from bruhos.schemas import Detection, Observation

        return Observation(t=0.0, frame=1,
                           objects=[Detection("block", "red", round(self.bearing, 2),
                                              round(self.distance_m, 3))])

    def act(self, primitive: str) -> bool:
        if primitive == "turn_left":
            self.bearing -= self.turn_step_deg
            self.turns += 1
        elif primitive == "turn_right":
            self.bearing += self.turn_step_deg
            self.turns += 1
        elif primitive == "forward":
            import math

            self.forwards += 1
            self.distance_m = max(0.05, self.distance_m - 0.05 * math.cos(math.radians(self.bearing)))
        return True

    def halt(self) -> None:
        pass


def test_look_at_converges_with_coarse_turn_step():
    from bruhos.schemas import Status
    from bruhos.skills import SkillContext, run_skill

    # 20 deg steps cannot land inside the fixed 8 deg aim band from 9-11 deg:
    # without a step-aware tolerance the robot oscillates until "aim timeout".
    for bearing in (9.0, 10.0, 11.0):
        body = _CoarseTurnBody(bearing)
        out = run_skill(SkillContext(body), SkillCall("look_at", {"target": "red_block"}))
        assert out.status is Status.OK, (bearing, out)
        assert body.turns <= 1


def test_walk_toward_converges_with_coarse_turn_step():
    from bruhos.schemas import Status
    from bruhos.skills import SkillContext, run_skill

    body = _CoarseTurnBody(16.0, turn_step_deg=30.0)
    out = run_skill(SkillContext(body), SkillCall("walk_toward", {"target": "red_block"}))
    assert out.status is Status.OK, out
    assert body.forwards > 0
