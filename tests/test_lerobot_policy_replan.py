from __future__ import annotations

import json

from bruhos.brain.adapters.lerobot_policy import LeRobotPolicyPlanner
from bruhos.schemas import Observation


def test_lerobot_policy_replan_includes_history_while_plan_keeps_base_payload():
    seen: list[dict] = []

    def fake_transport(url: str, headers: dict[str, str], body: bytes, timeout: float) -> bytes:
        seen.append(json.loads(body.decode()))
        return json.dumps({"plan": [{"skill": "wave", "args": {}}]}).encode()

    planner = LeRobotPolicyPlanner(url="http://127.0.0.1:8100/plan", transport=fake_transport)
    obs = Observation(t=1.0, frame=2)
    catalog = [{"name": "wave", "args": {}}]

    plan_calls = planner.plan("Wave hello", obs, catalog)
    assert len(plan_calls) == 1
    assert set(seen[0].keys()) == {"instruction", "observation", "skills"}

    history = [{"skill": "grab", "args": {"target": "red"}, "status": "failed", "reason": "out_of_reach"}]
    replan_calls = planner.replan("Pick up red", obs, catalog, history)
    assert len(replan_calls) == 1
    assert seen[1]["instruction"] == "Pick up red"
    assert seen[1]["skills"] == catalog
    assert seen[1]["history"] == history
