"""A fall visible only in the runtime's after-observation must still recover.

release() returns OK without observing after act(), so a robot that falls
during the put-down used to finish the episode as success/completed with
falls=0 while lying on the floor.
"""

from bruhos.brain.base import Planner
from bruhos.runtime import Runtime, RuntimeConfig
from bruhos.schemas import SkillCall
from bruhos.sim.kinematic import SimBody, World


class FixedPlanner(Planner):
    name = "fixed"

    def __init__(self, plan):
        self._plan = plan

    def plan(self, instruction, obs, catalog):
        return list(self._plan)


class FallOnReleaseBody(SimBody):
    def act(self, primitive):
        ok = super().act(primitive)
        if ok and primitive == "release":
            self.world.fallen, self.world.fell_forward = True, True
            self.world.events.append("fell")
        return ok


def _body_holding_red():
    world = World.tabletop()
    world.holding = world.get("red_block")
    return FallOnReleaseBody(world)


def test_fall_after_ok_skill_recovers_before_completing():
    body = _body_holding_red()
    ep = Runtime(body, FixedPlanner([SkillCall("release")])).run("Put it down.")
    assert ep.falls == 1 and ep.recoveries == 1
    assert "stood_up" in body.world.events and not body.world.fallen
    assert ep.success and ep.end_reason == "completed"
    kinds = [s.kind for s in ep.steps]
    assert kinds == ["skill", "recovery"]


def test_fall_after_ok_skill_without_recovery_budget_is_not_success():
    body = _body_holding_red()
    rt = Runtime(body, FixedPlanner([SkillCall("release")]),
                 config=RuntimeConfig(max_recoveries=0))
    ep = rt.run("Put it down.")
    assert ep.falls == 1 and ep.recoveries == 0
    assert not ep.success and ep.end_reason == "fallen, recovery budget exhausted"
