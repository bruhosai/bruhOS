"""follow_line must not oscillate when a correction turn overshoots the line.

With the TonyPi camera (hfov 62 degrees) a line 7.5 degrees to the right reads
offset +0.219, just outside LINE_DEADBAND. One 15-degree correction turn puts
it 7.5 degrees to the left (offset -0.219), also outside the deadband, so a
controller that always turns toward the offset reverses forever: on base,
follow_line(steps=3) burned the whole step budget alternating
turn_right/turn_left and never walked a single gait.
"""

import math

from bruhos.body.base import Body
from bruhos.schemas import Imu, LineReading, Observation, SkillCall, Status
from bruhos.skills import SkillContext, run_skill


class LineBody(Body):
    """Line at a fixed bearing (+left); offset (+right) from the camera geometry."""

    name = "line"
    turn_step_deg = 15.0

    def __init__(self, bearing_deg=-7.5):
        self.bearing = bearing_deg
        self.acts = []

    def observe(self):
        offset = -math.tan(math.radians(self.bearing)) / math.tan(math.radians(31.0))
        return Observation(t=0.0, frame=0, imu=Imu(),
                           line=LineReading(visible=True, offset=round(offset, 3)))

    def act(self, primitive):
        self.acts.append(primitive)
        if primitive == "turn_right":
            self.bearing += self.turn_step_deg
        elif primitive == "turn_left":
            self.bearing -= self.turn_step_deg
        return True

    def halt(self):
        pass


def test_correction_overshoot_walks_instead_of_oscillating():
    body = LineBody()
    out = run_skill(SkillContext(body, max_steps=20), SkillCall("follow_line", {"steps": 3}))
    assert out.status is Status.OK
    assert out.data["steps"] == 3
    assert body.acts.count("forward") == 3
    # No two correction turns in a row reverse each other without walking.
    assert all(a == "forward" or b == "forward" or a == b
               for a, b in zip(body.acts, body.acts[1:]))
