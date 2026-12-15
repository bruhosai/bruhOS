"""A planned ``stop`` whose halt() raises must still end the episode as stopped.

On base, ``builtin.stop`` called ``ctx.body.halt()`` unguarded, so a bridge
socket that was already closed (or an SDK stop that failed) made run_skill
raise, Runtime.run propagate the exception, and the sealed episode keep an
empty end_reason -- the one skill that must fail safe crashed the loop.
"""

from bruhos.body.base import Body
from bruhos.brain.base import Planner
from bruhos.runtime import Runtime
from bruhos.schemas import Observation, SkillCall, Status
from bruhos.skills import SkillContext, run_skill


class BadHaltBody(Body):
    name = "bad-halt"

    def observe(self):
        return Observation(t=0.0, frame=0)

    def act(self, primitive):
        return True

    def halt(self):
        raise RuntimeError("bridge socket already closed")


class StopPlanner(Planner):
    name = "stop-planner"

    def plan(self, instruction, obs, catalog):
        return [SkillCall("stop")]


def test_stop_skill_reports_stopped_when_halt_raises():
    out = run_skill(SkillContext(BadHaltBody()), SkillCall("stop"))
    assert out.status is Status.STOPPED
    assert out.detail == "halt failed: bridge socket already closed"
    assert out.data == {"halt_failed": True}


def test_runtime_ends_stopped_not_successful_when_halt_raises():
    ep = Runtime(BadHaltBody(), StopPlanner()).run("Stop.")
    assert ep.end_reason == "stopped"
    assert not ep.success
    assert ep.steps[-1].outcome["status"] == "stopped"
    assert ep.steps[-1].outcome["data"] == {"halt_failed": True}
