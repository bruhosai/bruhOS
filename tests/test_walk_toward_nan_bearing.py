import math

from bruhos.body.base import Body
from bruhos.schemas import Detection, Imu, LineReading, Observation, SkillCall, Status
from bruhos.skills import SkillContext, run_skill


class NanBearingBody(Body):
    name = "nan_bearing"

    def __init__(self):
        self.acts = []

    def observe(self):
        return Observation(t=0, frame=0,
                           objects=[Detection("block", "red", math.nan, 1.0)],
                           imu=Imu(), line=LineReading())

    def act(self, primitive):
        self.acts.append(primitive)
        return True

    def halt(self):
        pass


def test_nan_bearing_fails_walk_toward_instead_of_walking_forward():
    body = NanBearingBody()
    out = run_skill(SkillContext(body), SkillCall("walk_toward", {"target": "red_block"}))
    assert out.status is Status.FAILED
    assert "forward" not in body.acts
