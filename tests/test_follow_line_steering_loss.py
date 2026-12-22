"""follow_line must report failure when a steering turn loses sight of the line after prior progress."""

from bruhos.body.base import Body
from bruhos.brain.base import Planner
from bruhos.runtime import Runtime
from bruhos.schemas import Imu, LineReading, Observation, SkillCall, Status
from bruhos.sim.kinematic import SimBody, World
from bruhos.skills import SkillContext, run_skill


class LoseOnTurnAfterProgressBody(Body):
    """Centers the line for `forward_steps`, then offsets so a steering turn loses the line."""

    name = "lose-on-turn-after-progress"
    turn_step_deg = 15.0

    def __init__(self, *, offset: float = 0.5, forward_steps: int = 1):
        self._offset = offset
        self._remaining_forward = forward_steps
        self._visible = True
        self.primitives: list[str] = []

    def observe(self):
        if not self._visible:
            return Observation(t=0.0, frame=len(self.primitives), imu=Imu(),
                               line=LineReading(visible=False, offset=0.0))
        offset = 0.0 if self._remaining_forward > 0 else self._offset
        return Observation(t=0.0, frame=len(self.primitives), imu=Imu(),
                           line=LineReading(visible=True, offset=offset))

    def act(self, primitive):
        self.primitives.append(primitive)
        if primitive == "forward":
            self._remaining_forward -= 1
        elif primitive in ("turn_left", "turn_right"):
            self._visible = False
        return True

    def halt(self):
        pass


class FixedPlanner(Planner):
    name = "fixed"

    def __init__(self, plan):
        self._plan = plan

    def plan(self, instruction, obs, catalog):
        return list(self._plan)


def test_follow_line_lost_on_turn_right_after_progress_fails():
    body = LoseOnTurnAfterProgressBody(offset=0.5, forward_steps=1)
    out = run_skill(SkillContext(body), SkillCall("follow_line", {"steps": 20}))
    assert body.primitives == ["forward", "turn_right"]
    assert out.status is Status.FAILED
    assert out.detail == "lost line"
    assert out.data["steps"] == 1


def test_follow_line_lost_on_turn_left_after_progress_fails():
    body = LoseOnTurnAfterProgressBody(offset=-0.5, forward_steps=2)
    out = run_skill(SkillContext(body), SkillCall("follow_line", {"steps": 20}))
    assert body.primitives == ["forward", "forward", "turn_left"]
    assert out.status is Status.FAILED
    assert out.detail == "lost line"
    assert out.data["steps"] == 2


def test_runtime_seals_steering_loss_after_progress_as_failure():
    body = LoseOnTurnAfterProgressBody(offset=0.5, forward_steps=1)
    ep = Runtime(body, FixedPlanner([SkillCall("follow_line", {"steps": 20})])).run("Follow the line.")
    assert not ep.success
    assert ep.steps[0].outcome["status"] == "failed"
    assert ep.steps[0].outcome["detail"] == "lost line"
    assert ep.steps[0].outcome["data"]["steps"] == 1


def test_follow_line_still_succeeds_at_real_end_of_line_after_forward():
    body = SimBody(World.tabletop(line_m=0.05))
    out = run_skill(SkillContext(body), SkillCall("follow_line", {"steps": 20}))
    assert out.status is Status.OK
    assert out.detail == "end of line"
    assert out.data["steps"] >= 1
