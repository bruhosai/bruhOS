"""follow_line's spec promises "up to `steps` gait cycles", but only forward
primitives counted toward `steps`: correction turns were free, so
follow_line(steps=2) could execute 4 gait cycles (and up to max_steps turns
for steps=1) before reporting success.
"""

from bruhos.body.base import Body
from bruhos.schemas import Imu, LineReading, Observation, SkillCall, Status
from bruhos.skills import SkillContext, run_skill


class ScriptedLineBody(Body):
    name = "scripted"
    turn_step_deg = 15.0

    def __init__(self, offsets):
        self.offsets = offsets
        self.i = 0
        self.acts = []

    def observe(self):
        offset = self.offsets[min(self.i, len(self.offsets) - 1)]
        return Observation(t=0, frame=0, imu=Imu(),
                           line=LineReading(visible=True, offset=offset))

    def act(self, primitive):
        self.acts.append(primitive)
        self.i += 1
        return True

    def halt(self):
        pass


def test_correction_turns_count_toward_the_gait_cycle_budget():
    # Two correction turns, then centred: steps=2 is spent on the turns, so the
    # skill must stop after 2 gait cycles instead of driving on to 4.
    body = ScriptedLineBody([0.9, 0.9, 0.0, 0.0, 0.0])
    out = run_skill(SkillContext(body), SkillCall("follow_line", {"steps": 2}))
    assert body.acts == ["turn_right", "turn_right"]
    assert out.status is Status.FAILED


def test_centred_line_still_follows_the_requested_steps():
    body = ScriptedLineBody([0.0])
    out = run_skill(SkillContext(body), SkillCall("follow_line", {"steps": 3}))
    assert body.acts == ["forward"] * 3
    assert out.status is Status.OK
    assert out.data == {"steps": 3}
