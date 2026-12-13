from bruhos.brain.base import Planner
from bruhos.runtime import Runtime
from bruhos.schemas import SkillCall
from bruhos.sim.kinematic import SimBody


class FixedPlanner(Planner):
    name = "fixed"

    def __init__(self, plan):
        self._plan = plan

    def plan(self, instruction, obs, catalog):
        return list(self._plan)


def _run(skills):
    plan = [SkillCall(s) for s in skills]
    return Runtime(SimBody(), FixedPlanner(plan)).run("Do it.")


def test_stop_as_final_step_is_success():
    ep = _run(["wave", "stop"])
    assert ep.end_reason == "stopped"
    assert ep.success


def test_stop_mid_plan_is_not_success():
    # The mid-plan stop ends the episode: the second wave never runs,
    # so the episode must not report success just because the plan
    # also happens to end with a stop.
    ep = _run(["wave", "stop", "wave", "stop"])
    assert ep.end_reason == "stopped"
    assert [s.call["skill"] for s in ep.steps] == ["wave", "stop"]
    assert not ep.success
