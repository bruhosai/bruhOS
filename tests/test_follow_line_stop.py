"""follow_line must report STOPPED when an e-stop lands during a primitive.

``look_at``/``walk_toward`` check ``should_stop()`` at the top of their loop,
before their success condition, so a stop landing during ``act()`` wins over
success. ``follow_line`` only checked before ``act()`` and then returned its
success exits (``end of line`` / ``followed N steps``) straight after the
primitive, so an e-stop landing mid-primitive was sealed into the trace as a
successful line-follow and the runtime could complete the episode.
"""

from bruhos.body.base import Body
from bruhos.schemas import Imu, LineReading, Observation, SkillCall, Status
from bruhos.skills import SkillContext, run_skill


class StopDuringActBody(Body):
    """Line centred; the e-stop lands during the forward primitive."""

    name = "stop-during-act"

    def __init__(self, line_after=True):
        self.visible = True
        self.line_after = line_after
        self.stopped = False

    def observe(self):
        return Observation(t=0.0, frame=0, imu=Imu(),
                           line=LineReading(visible=self.visible, offset=0.0))

    def act(self, primitive):
        self.stopped = True  # Runtime.stop() from another thread
        self.visible = self.line_after
        return True

    def halt(self):
        self.stopped = True


def _run(body, steps):
    ctx = SkillContext(body, should_stop=lambda: body.stopped)
    return run_skill(ctx, SkillCall("follow_line", {"steps": steps}))


def test_stop_during_act_beats_end_of_line_success():
    out = _run(StopDuringActBody(line_after=False), steps=20)
    assert out.status is Status.STOPPED
    assert out.detail == "stop requested"
    assert out.data["steps"] == 1


def test_stop_during_final_step_beats_followed_success():
    out = _run(StopDuringActBody(line_after=True), steps=1)
    assert out.status is Status.STOPPED
    assert out.detail == "stop requested"
    assert out.data["steps"] == 1


def test_end_of_line_without_stop_still_ok():
    class EndBody(StopDuringActBody):
        def act(self, primitive):
            self.visible = False
            return True

    out = _run(EndBody(), steps=20)
    assert out.status is Status.OK
    assert out.detail == "end of line"
    assert out.data["steps"] == 1
