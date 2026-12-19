"""Aiming must not oscillate when one turn primitive is coarser than the aim window.

``turn_step_deg`` is a per-body calibration (configs/tonypi.toml,
configs/eliza_ainex.toml): one ``turn_left``/``turn_right`` primitive rotates
the robot by that many degrees. ``look_at`` only accepts a bearing within
8 degrees and ``walk_toward`` only walks within 12 degrees, so on a body
whose turn step is 30 degrees a target at bearing +14 can never satisfy
either window: turn_left overshoots to -16, turn_right returns to +14, and
the skill burns its whole step budget alternating turns until it times out
without ever facing or approaching a target that is already as centred as
the body's turn primitive allows.
"""

from bruhos.schemas import Detection, Observation, SkillCall, Status
from bruhos.skills import SkillContext, run_skill


class CoarseTurnBody:
    name = "coarse"
    turn_step_deg = 30.0

    def __init__(self, bearing=14.0, distance_m=1.0):
        self.bearing = bearing
        self.distance_m = distance_m
        self.acts = []

    def observe(self):
        return Observation(t=0.0, frame=0,
                           objects=[Detection("block", "red", self.bearing, self.distance_m)])

    def act(self, primitive):
        self.acts.append(primitive)
        if primitive == "turn_left":
            self.bearing -= self.turn_step_deg
        elif primitive == "turn_right":
            self.bearing += self.turn_step_deg
        elif primitive == "forward":
            self.distance_m = 0.05
        return True

    def halt(self):
        pass


def test_look_at_accepts_nearest_heading_a_coarse_turn_can_reach():
    body = CoarseTurnBody()
    out = run_skill(SkillContext(body, max_steps=10), SkillCall("look_at", {"target": "red_block"}))
    assert out.status is Status.OK
    assert body.acts == []


def test_walk_toward_walks_instead_of_oscillating_on_a_coarse_turn():
    body = CoarseTurnBody()
    out = run_skill(SkillContext(body, max_steps=10), SkillCall("walk_toward", {"target": "red_block"}))
    assert out.status is Status.OK
    assert body.acts == ["forward"]


def test_default_turn_step_aim_window_is_unchanged():
    # The shipped bodies turn 15 degrees: the 8-degree look_at window is
    # already reachable, so a target at +14 must still be turned toward.
    body = CoarseTurnBody()
    body.turn_step_deg = 15.0
    out = run_skill(SkillContext(body, max_steps=10), SkillCall("look_at", {"target": "red_block"}))
    assert out.status is Status.OK
    assert body.acts == ["turn_left"]
