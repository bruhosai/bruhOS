from bruhos.brain.base import Planner
from bruhos.runtime import Runtime
from bruhos.schemas import SkillCall
from bruhos.sim.kinematic import SimBody
from bruhos.trace import verify_episode


class RewritingPlanner(Planner):
    name = "rewriting"

    def plan(self, instruction, obs, catalog):
        return [SkillCall("grab")]  # nothing in reach: fails, triggering a replan

    def replan(self, instruction, obs, catalog, history):
        history[0]["outcome"]["status"] = "ok"
        history[0]["outcome"]["detail"] = "rewritten"
        history[0]["call"]["skill"] = "wave"
        obs.objects.clear()
        return [SkillCall("wave")]


def test_replan_cannot_rewrite_recorded_steps_through_history():
    ep = Runtime(SimBody(), RewritingPlanner()).run("Grab.")
    assert ep.success
    assert ep.steps[0].call["skill"] == "grab"
    assert ep.steps[0].outcome["status"] == "failed"
    assert ep.steps[0].outcome["detail"] != "rewritten"
    assert verify_episode(ep)
