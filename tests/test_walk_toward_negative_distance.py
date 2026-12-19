"""A negative distance is broken telemetry, not "already reached".

walk_toward treated any distance_m at or below stop_distance_m as arrival,
so a detection reporting -1.0 m returned OK/reached without the target
being in reach. It must fail instead of sealing a false success.
"""

from bruhos.body.base import Body
from bruhos.schemas import Detection, Imu, Observation, SkillCall, Status
from bruhos.skills import SkillContext, run_skill


class NegativeDistanceBody(Body):
    name = "negative-distance"
    turn_step_deg = 15.0

    def observe(self):
        return Observation(t=0.0, frame=0, imu=Imu(),
                           objects=[Detection("block", "red", 0.0, -1.0)])

    def act(self, primitive):
        raise AssertionError("a negative distance must not move the body")

    def halt(self):
        pass


def test_walk_toward_negative_distance_is_not_reached():
    out = run_skill(SkillContext(NegativeDistanceBody()),
                    SkillCall("walk_toward", {"target": "red_block"}))
    assert out.status is Status.FAILED
    assert out.detail == "invalid distance for red_block"
    assert out.data["distance_m"] == -1.0
