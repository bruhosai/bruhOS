"""follow_line(steps=0) is a no-op: it must not need a line in view.

The existing zero-steps test uses a sim where the line is visible, so the
entry check passed first. With no line visible, asking for zero steps
failed with "no line in view" even though no motion was requested.
"""

from bruhos.body.base import Body
from bruhos.schemas import Imu, LineReading, Observation, SkillCall, Status
from bruhos.skills import SkillContext, run_skill


class NoLineBody(Body):
    name = "no-line"
    turn_step_deg = 15.0

    def observe(self):
        return Observation(t=0.0, frame=0, imu=Imu(),
                           line=LineReading(visible=False, offset=0.0))

    def act(self, primitive):
        raise AssertionError("zero steps must not move the body")

    def halt(self):
        pass


def test_follow_line_zero_steps_without_a_line_is_a_noop():
    out = run_skill(SkillContext(NoLineBody()), SkillCall("follow_line", {"steps": 0}))
    assert out.status is Status.OK
    assert out.detail == "followed 0 steps"
    assert out.data["steps"] == 0
