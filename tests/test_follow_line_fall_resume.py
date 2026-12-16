"""follow_line must keep its step budget across a fall and recovery.

Progress lived only in a local counter: after a fall the runtime resumed the
identical follow_line(steps=N) call and the skill walked up to N *more*
steps. The step that fell was counted too, though it never moved the robot.
"""

import pytest

from bruhos.brain.base import Planner
from bruhos.runtime import Runtime
from bruhos.schemas import SkillCall
from bruhos.sim.kinematic import FORWARD_M, SimBody, World


class _Brain(Planner):
    name = "scripted"
    version = "scripted-0"

    def plan(self, instruction, obs, catalog):
        return [SkillCall("follow_line", {"steps": 5})]


def test_follow_line_budget_survives_a_fall():
    world = World.tabletop(line_m=10.0)
    # Fall on the 3rd locomotion primitive: 2 forwards land, the 3rd falls.
    body = SimBody(world, falls_at={3}, seed=0)
    ep = Runtime(body, _Brain()).run("Follow the line.")
    assert ep.success, ep.end_reason
    assert ep.falls == 1 and ep.recoveries == 1
    # Exactly the requested 5 gait cycles consumed the line, not 2 + 5.
    assert world.line_m == pytest.approx(10.0 - 5 * FORWARD_M)
