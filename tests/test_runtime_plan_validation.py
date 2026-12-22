"""Tests for rejecting malformed plan containers and non-SkillCall items in Runtime._plan()."""

from __future__ import annotations

import pytest

from bruhos.brain.base import Planner
from bruhos.runtime import Runtime
from bruhos.schemas import SkillCall, Status
from bruhos.sim.kinematic import SimBody
from bruhos.trace import verify_episode


class _RawReturnPlanner(Planner):
    name = "raw_return"
    version = "0.1"

    def __init__(self, first_return, replan_return=None):
        self._first = first_return
        self._replan = replan_return

    def plan(self, instruction, obs, catalog):
        return self._first

    def replan(self, instruction, obs, catalog, history):
        return self._replan


@pytest.mark.parametrize(
    "bad_plan",
    [
        "wave",
        b"wave",
        {"skill": "wave", "args": {}},
        None,
        42,
        ["wave"],
        [{"skill": "wave", "args": {}}],
        [SkillCall("wave"), "bad_step"],
    ],
)
def test_runtime_records_rejected_step_for_non_skillcall_plan(bad_plan):
    ep = Runtime(SimBody(), _RawReturnPlanner(bad_plan)).run("Wave hello.")
    assert not ep.success
    assert ep.end_reason.startswith("plan rejected:"), ep.end_reason
    assert len(ep.steps) == 1
    assert ep.steps[0].kind == "rejected"
    assert ep.steps[0].outcome["status"] == Status.REJECTED.value
    assert ep.plan == []
    assert verify_episode(ep)


def test_runtime_records_rejected_step_for_non_skillcall_replan():
    # First plan fails (red_block not in reach for immediate grab), triggering replan.
    ep = Runtime(
        SimBody(),
        _RawReturnPlanner([SkillCall("grab")], replan_return="wave"),
    ).run("Grab something.")
    assert not ep.success
    assert ep.end_reason.startswith("plan rejected:"), ep.end_reason
    assert ep.steps[-1].kind == "rejected"
    assert ep.steps[-1].outcome["status"] == Status.REJECTED.value
    assert verify_episode(ep)


def test_runtime_still_accepts_generator_of_skillcalls():
    def _gen():
        yield SkillCall("wave")

    ep = Runtime(SimBody(), _RawReturnPlanner(_gen())).run("Wave hello.")
    assert ep.success
    assert ep.end_reason == "completed"
    assert len(ep.steps) == 1
    assert ep.steps[0].call["skill"] == "wave"
    assert verify_episode(ep)
