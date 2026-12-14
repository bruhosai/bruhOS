"""The observation taken after the final budgeted primitive still counts.

``look_at`` and ``walk_toward`` check the observation at the top of each
budgeted iteration, act, then re-observe. When the goal is reached (or the
robot falls) on the last allowed primitive, the loop ended before that final
observation was ever checked, so a successful alignment reported "aim
timeout", a reached target reported "walk timeout", and a fall on the last
step was misreported as a timeout failure instead of triggering recovery.
"""

from bruhos.body.base import Body
from bruhos.schemas import Detection, Imu, Observation, SkillCall, Status
from bruhos.skills import SkillContext, run_skill


class AlignBody(Body):
    """Target starts 20 deg off-axis and 0.5 m away; one primitive aligns/reaches it."""

    name = "align"
    turn_step_deg = 20.0

    def __init__(self, fall_on_act=False, align=True, drift_on_forward=False):
        self.bearing = 20.0
        self.distance = 0.5
        self.fallen = False
        self.fall_on_act = fall_on_act
        self.align = align
        self.drift_on_forward = drift_on_forward
        self.acts: list[str] = []

    def observe(self):
        return Observation(
            t=0.0, frame=len(self.acts),
            objects=[Detection("block", "red", self.bearing, self.distance)],
            imu=Imu(fallen=self.fallen, fell_forward=True if self.fallen else None),
        )

    def act(self, primitive):
        self.acts.append(primitive)
        if self.fall_on_act:
            self.fallen = True
            return True
        if self.align and primitive in ("turn_left", "turn_right"):
            self.bearing = 0.0
        elif self.align and primitive == "forward":
            self.distance = 0.05
            if self.drift_on_forward:
                self.bearing = 30.0
        return True

    def halt(self):
        pass


def test_look_at_succeeds_when_the_final_turn_aligns():
    body = AlignBody()
    out = run_skill(SkillContext(body, max_steps=1), SkillCall("look_at", {"target": "red_block"}))
    assert out.status is Status.OK
    assert body.acts == ["turn_left"]


def test_walk_toward_succeeds_when_the_final_step_reaches():
    body = AlignBody()
    # One turn to face the target, then the forward step that reaches it is
    # the final budgeted primitive.
    out = run_skill(SkillContext(body, max_steps=2), SkillCall("walk_toward", {"target": "red_block"}))
    assert out.status is Status.OK
    assert out.data["distance_m"] == 0.05
    assert body.acts == ["turn_left", "forward"]


def test_walk_toward_final_step_off_axis_is_not_reached():
    # The final forward step lands within reach but 30 deg off-axis:
    # within stop distance is not "reached" while the target sits
    # outside the walk aim tolerance, so the post-loop check must
    # apply the same bearing condition the loop's aim step uses.
    body = AlignBody(drift_on_forward=True)
    body.bearing = 0.0
    out = run_skill(SkillContext(body, max_steps=1), SkillCall("walk_toward", {"target": "red_block"}))
    assert out.status is Status.FAILED
    assert out.detail == "walk timeout"
    assert body.acts == ["forward"]


def test_a_fall_on_the_final_step_is_fallen_not_a_timeout():
    for skill in ("look_at", "walk_toward"):
        body = AlignBody(fall_on_act=True)
        out = run_skill(SkillContext(body, max_steps=1), SkillCall(skill, {"target": "red_block"}))
        assert out.status is Status.FALLEN, skill


def test_still_a_timeout_when_the_budget_runs_out_first():
    body = AlignBody(align=False)
    out = run_skill(SkillContext(body, max_steps=2), SkillCall("look_at", {"target": "red_block"}))
    assert out.status is Status.FAILED
    assert out.detail == "aim timeout"
    assert body.acts == ["turn_left", "turn_left"]


def test_already_facing_needs_no_budget():
    body = AlignBody()
    body.bearing = 0.0
    out = run_skill(SkillContext(body, max_steps=0), SkillCall("look_at", {"target": "red_block"}))
    assert out.status is Status.OK
    assert body.acts == []
