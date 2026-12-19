"""A NaN line offset is no steering reading, not a centred line.

follow_line compared the offset against the deadband; both comparisons are
False for NaN, so it fell through to "forward" and drove on a reading that
says nothing about where the line is. It must fail without moving.
"""

import math

from bruhos.body.base import Body
from bruhos.schemas import Imu, LineReading, Observation, SkillCall, Status
from bruhos.skills import SkillContext, run_skill


class NanLineBody(Body):
    name = "nan-line"
    turn_step_deg = 15.0

    def observe(self):
        return Observation(t=0.0, frame=0, imu=Imu(),
                           line=LineReading(visible=True, offset=math.nan))

    def act(self, primitive):
        raise AssertionError("a NaN offset must not move the body")

    def halt(self):
        pass


def test_follow_line_nan_offset_fails_without_moving():
    out = run_skill(SkillContext(NanLineBody()), SkillCall("follow_line", {"steps": 3}))
    assert out.status is Status.FAILED
    assert out.detail == "invalid line offset"
    assert out.data["steps"] == 0
