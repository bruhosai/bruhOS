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


@pytest.mark.parametrize("skill", ["grab", "release", "stand_up"])
def test_stop_during_skill_reports_stopped_not_failed(skill):
    """An e-stop landing mid-primitive must surface as STOPPED (like kick/wave via
    _refused), not FAILED — FAILED sends the runtime down the replan path and
    mislabels the trace. stand_up must also not dispatch its second recovery
    primitive after the stop."""
    from bruhos.schemas import Status
    from bruhos.sim import SimBody, World
    from bruhos.skills import SkillContext, run_skill

    body = SimBody(World.tabletop())
    if skill == "stand_up":
        body.world.fallen, body.world.fell_forward = True, True
    stopped, dispatched = [], []
    orig_act = body.act

    def act(primitive):
        dispatched.append(primitive)
        stopped.append(True)  # stop lands while the primitive runs
        body.halt()
        return orig_act(primitive)

    body.act = act
    out = run_skill(SkillContext(body, should_stop=lambda: bool(stopped)), SkillCall(skill, {}))
    assert out.status is Status.STOPPED
    if skill == "stand_up":
        assert dispatched == ["stand_up_front"]  # no second dispatch after the stop
