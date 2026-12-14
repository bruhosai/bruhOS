"""The target scan must respect the skill step budget (SECURITY.md: every skill
is bounded by a step budget; RuntimeConfig.max_skill_steps is the primitive
budget inside one skill). A body calibrated with a small turn step needed
360/step turn primitives for one scan, ignoring max_steps entirely."""

from bruhos.body.base import Body
from bruhos.schemas import Detection, Imu, LineReading, Observation, SkillCall, Status
from bruhos.skills import SkillContext, run_skill


class ScanningBody(Body):
    """Target absent unless ``appear_after`` turns have run."""

    name = "scanning"

    def __init__(self, turn_step_deg=15.0, appear_after=None):
        self.turn_step_deg = turn_step_deg
        self.appear_after = appear_after
        self.acts = []

    def observe(self):
        objects = []
        if self.appear_after is not None and len(self.acts) >= self.appear_after:
            objects = [Detection("block", "red", 0.0, 0.5)]
        return Observation(t=0, frame=0, objects=objects, imu=Imu(), line=LineReading())

    def act(self, primitive):
        self.acts.append(primitive)
        return True

    def halt(self):
        pass


def _detect(body, max_steps):
    return run_skill(SkillContext(body, max_steps=max_steps),
                     SkillCall("detect", {"target": "red_block"}))


def test_small_turn_step_scan_is_capped_by_the_step_budget():
    body = ScanningBody(turn_step_deg=1.0)          # full scan would be 360 turns
    out = _detect(body, max_steps=120)
    assert out.status is Status.FAILED
    assert len(body.acts) == 120
    assert "full scan" not in out.detail            # it never completed one


def test_scan_stops_at_a_small_budget():
    body = ScanningBody(turn_step_deg=15.0)         # full scan would be 24 turns
    out = _detect(body, max_steps=5)
    assert out.status is Status.FAILED
    assert body.acts == ["turn_left"] * 5


def test_target_found_within_budget_still_succeeds():
    body = ScanningBody(turn_step_deg=15.0, appear_after=3)
    out = _detect(body, max_steps=5)
    assert out.status is Status.OK
    assert len(body.acts) == 3


def test_full_scan_unchanged_when_budget_allows_it():
    body = ScanningBody(turn_step_deg=15.0)
    out = _detect(body, max_steps=120)
    assert out.status is Status.FAILED
    assert len(body.acts) == 24
    assert "full scan" in out.detail
