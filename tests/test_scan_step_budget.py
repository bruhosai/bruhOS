"""Scan turns must draw on the skill's primitive budget.

``RuntimeConfig.max_skill_steps`` is documented as the "primitive budget
inside one skill", but ``_scan`` ignored it: with ``max_steps=1`` and the
target directly behind the robot, ``detect`` ran 10 ``turn_left`` primitives
and reported success, and ``look_at``/``walk_toward`` ran 11 before timing
out. The budget must bound every primitive a skill dispatches, scan included.
"""

from bruhos.schemas import SkillCall, Status
from bruhos.sim.kinematic import SimBody, World, WorldObject
from bruhos.skills import SkillContext, run_skill


class _CountingBody(SimBody):
    def __init__(self, world):
        super().__init__(world)
        self.acts = []

    def act(self, primitive):
        self.acts.append(primitive)
        return super().act(primitive)


def _behind(distance=0.6):
    return _CountingBody(World(objects=[WorldObject("block", "red", -distance, 0.0)]))


def test_detect_scan_respects_step_budget():
    body = _behind()
    out = run_skill(SkillContext(body, max_steps=1), SkillCall("detect", {"target": "red_block"}))
    assert out.status is Status.FAILED
    assert "step budget" in out.detail
    assert len(body.acts) <= 1


def test_look_at_scan_respects_step_budget():
    body = _behind()
    out = run_skill(SkillContext(body, max_steps=1), SkillCall("look_at", {"target": "red_block"}))
    assert out.status is Status.FAILED
    assert len(body.acts) <= 1


def test_walk_toward_scan_respects_step_budget():
    body = _behind()
    out = run_skill(SkillContext(body, max_steps=1),
                    SkillCall("walk_toward", {"target": "red_block"}))
    assert out.status is Status.FAILED
    assert len(body.acts) <= 1


def test_default_budget_scan_still_finds_target_behind():
    body = _behind()
    out = run_skill(SkillContext(body), SkillCall("detect", {"target": "red_block"}))
    assert out.status is Status.OK
    assert body.acts == ["turn_left"] * 10


def test_exact_budget_still_succeeds_without_extra_primitive():
    # 10 scan turns bring the close target into view already within reach;
    # success must not need an 11th primitive.
    body = _behind(distance=0.08)
    out = run_skill(SkillContext(body, max_steps=10),
                    SkillCall("walk_toward", {"target": "red_block"}))
    assert out.status is Status.OK
    assert len(body.acts) == 10


def test_look_at_exact_budget_still_faces_target():
    # 10 scan turns + 2 aim turns land exactly on the target.
    body = _behind()
    out = run_skill(SkillContext(body, max_steps=12), SkillCall("look_at", {"target": "red_block"}))
    assert out.status is Status.OK
    assert len(body.acts) == 12
