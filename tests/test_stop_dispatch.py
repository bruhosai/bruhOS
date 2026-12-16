"""Dispatching ``stop`` must halt the body without consulting ``should_stop``.

``run_skill`` exempts the stop skill from the stop check, but it evaluated
``ctx.should_stop()`` before comparing the skill name, so a stop predicate
that raised (or had side effects) ran anyway and could prevent the halt —
the one dispatch that must always go through.
"""

from bruhos.body.base import Body
from bruhos.schemas import Imu, LineReading, Observation, SkillCall, Status
from bruhos.skills import SkillContext, run_skill


class _Body(Body):
    name = "stub"
    turn_step_deg = 15.0

    def __init__(self):
        self.halted = False
        self.acts: list[str] = []

    def observe(self):
        return Observation(t=0, frame=0, objects=[], imu=Imu(),
                           line=LineReading(visible=False, offset=0.0))

    def act(self, primitive):
        self.acts.append(primitive)
        return True

    def halt(self):
        self.halted = True


def _broken_predicate():
    raise RuntimeError("stop predicate broken")


def test_stop_halts_without_consulting_should_stop():
    body = _Body()
    out = run_skill(SkillContext(body, should_stop=_broken_predicate), SkillCall("stop"))
    assert out.status is Status.STOPPED
    assert body.halted


def test_non_stop_skill_still_consults_should_stop():
    body = _Body()
    out = run_skill(SkillContext(body, should_stop=lambda: True), SkillCall("wave"))
    assert out.status is Status.STOPPED
    assert body.acts == []
