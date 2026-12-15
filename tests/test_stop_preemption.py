"""A malformed ``stop`` must still halt: stop preempts everything (SECURITY.md).

On base, ``run_skill(stop(now=True))`` raised SkillError for the unknown arg
and ``STOP`` / ``" stop "`` raised "unregistered skill" -- in every case
``body.halt()`` was never called, so the one skill that must fail safe failed
open. Extra args on stop cannot cause motion, so they are dropped; every
other skill remains strictly validated.
"""

import pytest

from bruhos.body.base import Body
from bruhos.schemas import Observation, SkillCall, Status
from bruhos.skills import SkillContext, SkillError, run_skill, validate


class _Body(Body):
    name = "recording"

    def __init__(self):
        self.halted = False
        self.acts = []

    def observe(self):
        return Observation(t=0, frame=0)

    def act(self, primitive):
        self.acts.append(primitive)
        return True

    def halt(self):
        self.halted = True


@pytest.mark.parametrize("call", [
    SkillCall("stop", {"now": True}),
    SkillCall("stop", {"servo_7": 1500}),
    SkillCall("STOP"),
    SkillCall(" stop "),
])
def test_malformed_stop_still_halts(call):
    body = _Body()
    out = run_skill(SkillContext(body), call)
    assert out.status is Status.STOPPED
    assert body.halted and body.acts == []


def test_validate_normalizes_stop():
    assert validate(SkillCall("STOP", {"now": True})) == SkillCall("stop", {})


def test_other_skills_stay_strict():
    body = _Body()
    with pytest.raises(SkillError):
        run_skill(SkillContext(body), SkillCall("wave", {"now": True}))
    with pytest.raises(SkillError):
        run_skill(SkillContext(body), SkillCall("stop_now"))
    assert not body.halted and body.acts == []
