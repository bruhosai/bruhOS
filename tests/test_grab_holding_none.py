from bruhos.body.base import Body
from bruhos.schemas import Imu, LineReading, Observation, SkillCall, Status
from bruhos.skills import SkillContext, run_skill


class EmptyHandBody(Body):
    name = "empty_hand"

    def observe(self):
        return Observation(t=0, frame=0, objects=[], imu=Imu(), line=LineReading(), holding=None)

    def act(self, primitive):
        return True

    def halt(self):
        pass


def test_grab_that_leaves_the_hand_empty_is_not_a_success():
    out = run_skill(SkillContext(EmptyHandBody()), SkillCall("grab"))
    assert out.status is Status.FAILED
