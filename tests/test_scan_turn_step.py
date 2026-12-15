"""_scan must cover a full revolution for any calibrated turn step.

On base, ``turns = int(360 / turn_step_deg)`` truncated: with a 100-degree
step it turned only 3 times (headings 0/100/200/300) and reported
"not found after full scan" without ever checking the last sector, and a
zero step crashed with ZeroDivisionError instead of a FAILED outcome.
"""

from bruhos.body.base import Body
from bruhos.schemas import Detection, Observation, SkillCall, Status
from bruhos.skills import SkillContext, run_skill


class _StepBody(Body):
    """Target becomes visible only after ``visible_after`` left turns."""

    def __init__(self, step, visible_after=4):
        self.turn_step_deg = step
        self.visible_after = visible_after
        self.turns = 0

    def observe(self):
        objs = [Detection("block", "red", 0.0, 0.5)] if self.turns >= self.visible_after else []
        return Observation(t=0, frame=self.turns, objects=objs)

    def act(self, primitive):
        self.turns += 1
        return True

    def halt(self):
        pass


def test_scan_covers_final_partial_sector():
    body = _StepBody(100.0)
    out = run_skill(SkillContext(body), SkillCall("detect", {"target": "red_block"}))
    assert out.status is Status.OK
    assert body.turns == 4


def test_scan_rejects_non_positive_step_without_crashing():
    out = run_skill(SkillContext(_StepBody(0.0)), SkillCall("detect", {"target": "red_block"}))
    assert out.status is Status.FAILED
    assert "turn_step_deg" in out.detail
