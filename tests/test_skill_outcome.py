"""A skill that returns something other than an Outcome must fail the step, not crash.

Failing-test-first for a reproduced defect: on base, a skill implementation
returning ``None`` (or a plain dict) after acting on the body made
``Runtime.run`` raise ``AttributeError`` while recording the step, losing the
episode summary even though the primitive had already run. The dispatch
boundary must turn an unusable return value into a recorded FAILED outcome so
the runtime can replan or end the episode cleanly.
"""

import pytest

from bruhos.brain.base import Planner
from bruhos.runtime import Runtime
from bruhos.schemas import SkillCall, Status
from bruhos.sim.kinematic import SimBody, World
from bruhos.skills import SkillContext, run_skill
from bruhos.skills import registry


@pytest.mark.parametrize("bad", [None, {"status": "ok"}, "ok"])
def test_run_skill_rejects_non_outcome_return(monkeypatch, bad):
    monkeypatch.setitem(registry._IMPL, "wave", lambda ctx, args: bad)
    out = run_skill(SkillContext(SimBody(World.tabletop())), SkillCall("wave"))
    assert out.status is Status.FAILED
    assert "invalid outcome" in out.detail


class _WavePlanner(Planner):
    name = "wave-only"

    def plan(self, instruction, obs, catalog):
        return [SkillCall("wave")]


def test_runtime_records_failed_step_instead_of_crashing(monkeypatch):
    def wave_then_none(ctx, args):
        ctx.body.act("wave")
        return None

    monkeypatch.setitem(registry._IMPL, "wave", wave_then_none)
    ep = Runtime(SimBody(World.tabletop()), _WavePlanner()).run("Wave hello.")
    assert not ep.success
    assert ep.steps
    assert all(s.outcome["status"] == Status.FAILED.value for s in ep.steps)
    assert "invalid outcome" in ep.steps[0].outcome["detail"]
