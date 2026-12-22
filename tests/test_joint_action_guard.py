"""Regression tests for continuous joint-action rejection in guard_no_joint_actions / parse_plan."""

import pytest

from bruhos.brain.base import IntegrationError, Planner, guard_no_joint_actions, parse_plan
from bruhos.runtime import Runtime
from bruhos.sim.kinematic import SimBody


@pytest.mark.parametrize("payload", [
    {"action": [0.1, -0.2, 0.3, 0.0]},
    {"action": [[0.1, -0.2], [0.3, -0.4]]},
    {"action": 0.5},
    {"plan": [{"skill": "wave", "args": {}}], "action": [0.1, -0.2, 0.3]},
])
def test_guard_rejects_singular_action_key(payload):
    with pytest.raises(IntegrationError):
        guard_no_joint_actions(payload)
    with pytest.raises(IntegrationError):
        parse_plan(payload)


@pytest.mark.parametrize("payload", [
    ({"skill": "wave", "args": {}}, [0.1, -0.2, 0.3]),
    ("wave", (0.1, 0.2)),
    {"plan": ({"skill": "wave", "args": {}}, [0.1, -0.2, 0.3])},
])
def test_guard_rejects_mixed_tuple_with_joint_chunk(payload):
    with pytest.raises(IntegrationError):
        guard_no_joint_actions(payload)
    with pytest.raises(IntegrationError):
        parse_plan(payload)


def test_runtime_records_integration_error_for_singular_action_payload():
    class RawActionBrain(Planner):
        name = "raw_action"

        def plan(self, instruction, obs, catalog):
            return parse_plan({"action": [0.05, -0.1, 0.2]})

    body = SimBody()
    ep = Runtime(body, RawActionBrain()).run("Wave hello.")
    assert not ep.success
    assert ep.steps[0].kind == "rejected"
    assert ep.steps[0].call == {"skill": "plan", "args": {"error": "IntegrationError"}}
    assert body.world.events == []


def test_valid_plan_and_non_numeric_action_metadata_still_pass():
    calls = parse_plan({"plan": [{"skill": "wave", "args": {}}], "action": "wave"})
    assert len(calls) == 1 and calls[0].skill == "wave"
    guard_no_joint_actions({"plan": [{"skill": "grab", "args": {}}], "action": True})
