"""A generic brain failure must leave a rejected step in the trace.

Malformed plans (SkillError/ValueError) already record a "rejected" step,
but a transport error, a missing reasoner, or a malformed chat payload fell
into the generic handler and sealed an episode with zero steps -- nothing in
the trace explained why no plan was ever produced.
"""

from bruhos.brain.base import Planner
from bruhos.runtime import Runtime
from bruhos.schemas import SkillCall
from bruhos.sim.kinematic import SimBody


class ExplodingPlanner(Planner):
    name = "exploding"

    def plan(self, instruction, obs, catalog):
        raise RuntimeError("connection reset by peer")


class FailThenExplodePlanner(Planner):
    name = "fail-then-explode"

    def plan(self, instruction, obs, catalog):
        return [SkillCall("grab")]          # nothing in reach -> FAILED

    def replan(self, instruction, obs, catalog, history):
        raise ConnectionError("brain unreachable")


def test_brain_error_records_rejected_step():
    ep = Runtime(SimBody(), ExplodingPlanner()).run("Wave hello.")
    assert not ep.success
    assert ep.end_reason == "brain error: connection reset by peer"
    assert len(ep.steps) == 1
    step = ep.steps[0]
    assert step.kind == "rejected"
    assert step.call == {"skill": "plan", "args": {"error": "RuntimeError"}}
    assert step.outcome["status"] == "rejected"
    assert "connection reset by peer" in step.outcome["detail"]


def test_replan_brain_error_records_rejected_step_after_failed_skill():
    ep = Runtime(SimBody(), FailThenExplodePlanner()).run("Grab it.")
    assert not ep.success
    assert ep.end_reason == "brain error: brain unreachable"
    assert [s.kind for s in ep.steps] == ["skill", "rejected"]
    assert ep.steps[-1].call["args"] == {"error": "ConnectionError"}
