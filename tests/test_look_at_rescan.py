"""look_at must survive losing the target for a frame, like walk_toward does.

A perception dropout (bridge entities refresh asynchronously, a camera frame
misses the blob) or a coarse turn step overshooting the field of view makes
one observation come back without the target. walk_toward rescans in that
case; look_at used to fail the whole skill on the first empty frame.
"""

from bruhos.body.base import Body
from bruhos.schemas import Detection, Imu, LineReading, Observation, SkillCall, Status
from bruhos.skills import SkillContext, run_skill


class FlickeringBody(Body):
    """Target at +20 degrees, gone after the first turn, centred after the second."""

    name = "flickering"
    turn_step_deg = 15.0

    def __init__(self, reappears=True):
        self.reappears = reappears
        self.acts: list[str] = []

    def observe(self):
        if not self.acts:
            objects = [Detection("block", "red", 20.0, 0.5)]
        elif len(self.acts) == 1 or not self.reappears:
            objects = []
        else:
            objects = [Detection("block", "red", 0.0, 0.5)]
        return Observation(t=0, frame=0, objects=objects, imu=Imu(), line=LineReading())

    def act(self, primitive):
        self.acts.append(primitive)
        return True

    def halt(self):
        pass


def test_look_at_rescans_after_losing_the_target():
    body = FlickeringBody()
    out = run_skill(SkillContext(body, max_steps=20), SkillCall("look_at", {"target": "red_block"}))
    assert out.status is Status.OK
    assert body.acts == ["turn_left", "turn_left"]


def test_look_at_still_fails_when_the_target_never_reappears():
    body = FlickeringBody(reappears=False)
    out = run_skill(SkillContext(body, max_steps=20), SkillCall("look_at", {"target": "red_block"}))
    assert out.status is Status.FAILED
    assert "not found after full scan" in out.detail
    assert len(body.acts) == 25          # one aim turn + one bounded 24-turn rescan
