"""walk_toward must leave the robot facing the target, not just near it.

Production plans chain walk_toward straight into grab/kick/release with no
look_at between (rules planner), and those primitives only work in a cone in
front of the robot. A target already inside stop_distance_m but off to the
side (bridge entities report bearings well outside the camera cone) used to
report "reached" with zero turns, so the following grab/kick was doomed.
"""

from bruhos.body.base import Body
from bruhos.schemas import Detection, Imu, LineReading, Observation, SkillCall, Status
from bruhos.skills import SkillContext, run_skill


class SideTargetBody(Body):
    """One block at a fixed distance; turning rotates its bearing by the turn step."""

    name = "side_target"
    turn_step_deg = 15.0

    def __init__(self, bearing_deg, distance_m):
        self.bearing_deg = bearing_deg
        self.distance_m = distance_m
        self.acts = []

    def observe(self):
        return Observation(
            t=0, frame=0,
            objects=[Detection("block", "red", self.bearing_deg, self.distance_m)],
            imu=Imu(), line=LineReading(),
        )

    def act(self, primitive):
        self.acts.append(primitive)
        if primitive == "turn_left":
            self.bearing_deg -= self.turn_step_deg
        elif primitive == "turn_right":
            self.bearing_deg += self.turn_step_deg
        elif primitive == "forward":
            self.distance_m = round(max(0.0, self.distance_m - 0.05), 3)
        return True

    def halt(self):
        pass


def _walk(body):
    return run_skill(SkillContext(body), SkillCall("walk_toward", {"target": "red_block"}))


def test_close_side_target_is_faced_before_reached():
    body = SideTargetBody(bearing_deg=60.0, distance_m=0.05)  # inside default stop 0.1 m
    out = _walk(body)
    assert out.status is Status.OK
    assert body.acts == ["turn_left"] * 4  # 60 -> 45 -> 30 -> 15 -> 0, then reached
    assert abs(body.bearing_deg) <= 12.0


def test_close_facing_target_still_reached_without_motion():
    body = SideTargetBody(bearing_deg=5.0, distance_m=0.05)
    out = _walk(body)
    assert out.status is Status.OK
    assert body.acts == []


def test_far_aligned_target_still_walks_forward():
    body = SideTargetBody(bearing_deg=0.0, distance_m=0.3)
    out = _walk(body)
    assert out.status is Status.OK
    assert body.acts == ["forward"] * 4  # 0.3 -> 0.1 m
