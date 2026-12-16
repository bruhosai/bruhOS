import json

import pytest

from bruhos.brain import IntegrationError, make_planner, parse_plan
from bruhos.brain.adapters.groot_s2 import GR00TS2Planner
from bruhos.brain.adapters.lfm3_omni import LFM3OmniPlanner, plan_schema
from bruhos.brain.adapters.lerobot_policy import LeRobotPolicyPlanner
from bruhos.brain.adapters.openai import OpenAICompatPlanner
from bruhos.brain.adapters.qwen_vl import QwenVLPlanner
from bruhos.runtime import Runtime
from bruhos.sim.kinematic import SimBody

PLAN = ["detect", "walk_toward(red_block)", "grab", "walk_toward(box)", "release"]
PLAN_JSON = {"plan": [{"skill": "detect", "args": {}},
                      {"skill": "walk_toward", "args": {"target": "red_block"}},
                      {"skill": "grab", "args": {}},
                      {"skill": "walk_toward", "args": {"target": "box"}},
                      {"skill": "release", "args": {}}]}


def fake_chat(captured):
    def transport(url, headers, body, timeout):
        captured.append((url, headers, json.loads(body)))
        return json.dumps({"choices": [{"message": {"content": json.dumps(PLAN_JSON)}}]}).encode()
    return transport


def _run(brain):
    body = SimBody()
    ep = Runtime(body, brain).run("Put the red one in the box.")
    return ep, body


@pytest.mark.parametrize("brain", [
    lambda: make_planner("rules"),
    lambda: OpenAICompatPlanner(base_url="https://x/v1", api_key="k", transport=fake_chat([])),
    lambda: QwenVLPlanner(transport=fake_chat([])),
    lambda: LFM3OmniPlanner(transport=fake_chat([])),
    lambda: GR00TS2Planner(reasoner=lambda frame, text, obs: PLAN),
    lambda: LeRobotPolicyPlanner(transport=lambda *a: json.dumps(PLAN_JSON).encode()),
])
def test_swapping_brain_keeps_skill_names(brain):
    ep, body = _run(brain())
    assert ep.success, ep.end_reason
    assert [c["skill"] for c in ep.plan] == ["detect", "walk_toward", "grab", "walk_toward", "release"]
    assert "in_box:red_block" in body.world.events


def test_openai_request_shape():
    cap = []
    OpenAICompatPlanner(base_url="https://h/v1", model="m", api_key="k", transport=fake_chat(cap)).plan(
        "Wave.", SimBody().observe(), [])
    url, headers, payload = cap[0]
    assert url == "https://h/v1/chat/completions"
    assert headers["Authorization"] == "Bearer k"
    assert payload["model"] == "m" and payload["temperature"] == 0
    assert payload["response_format"] == {"type": "json_object"}


def test_qwen_vl_attaches_frame():
    cap = []
    QwenVLPlanner(transport=fake_chat(cap), frame_provider=lambda: b"\xff\xd8jpeg").plan("Wave.", SimBody().observe(), [])
    content = cap[0][2]["messages"][-1]["content"]
    assert content[0]["type"] == "image_url" and content[0]["image_url"]["url"].startswith("data:image/jpeg;base64,")


def test_lfm3_omni_request_shape():
    from bruhos.skills import CATALOG

    cap = []
    LFM3OmniPlanner(transport=fake_chat(cap), frame_provider=lambda: b"\xff\xd8jpeg").plan("Wave.", SimBody().observe(), CATALOG)
    url, _, payload = cap[0]
    assert url == "http://127.0.0.1:8080/v1/chat/completions"
    assert payload["chat_template_kwargs"] == {"enable_thinking": False}
    assert payload["response_format"]["type"] == "json_schema"
    image, text = payload["messages"][-1]["content"]
    assert image["type"] == "image_url" and text["text"].endswith("Instruction: Wave.")
    assert '"name": "red_block"' in text["text"] and "bearing_deg" not in text["text"]
    assert payload["messages"][1]["role"] == "user" and payload["messages"][2]["role"] == "assistant"


def test_lfm3_omni_schema_only_admits_catalog_skills():
    from bruhos.skills import CATALOG

    calls = plan_schema(CATALOG)["properties"]["plan"]["items"]["anyOf"]
    assert sorted(c["properties"]["skill"]["const"] for c in calls) == sorted(s["skill"] for s in CATALOG)
    kick = next(c for c in calls if c["properties"]["skill"]["const"] == "kick")["properties"]["args"]
    assert kick["properties"]["foot"]["enum"] == ["left", "right"] and kick["additionalProperties"] is False


def test_lfm3_omni_unconstrained_falls_back_to_json_object():
    cap = []
    LFM3OmniPlanner(constrain=False, transport=fake_chat(cap)).plan("Wave.", SimBody().observe(), [])
    assert cap[0][2]["response_format"] == {"type": "json_object"}


def test_groot_joint_chunk_is_integration_error():
    chunk = [[0.01 * j for j in range(16)] for _ in range(8)]       # 8 x 16-servo action chunk
    with pytest.raises(IntegrationError):
        GR00TS2Planner(reasoner=lambda *a: chunk).plan("Grab it.", SimBody().observe(), [])
    with pytest.raises(IntegrationError):
        parse_plan({"actions": chunk})


def test_groot_stub_without_reasoner():
    with pytest.raises(NotImplementedError):
        GR00TS2Planner().plan("Wave.", SimBody().observe(), [])


def test_joint_chunk_rejected_by_runtime_not_executed():
    body = SimBody()
    ep = Runtime(body, GR00TS2Planner(reasoner=lambda *a: [[0.1] * 16])).run("Wave.")
    assert not ep.success and ep.steps[0].kind == "rejected"
    assert body.world.events == []


def test_fenced_json_parses():
    assert len(parse_plan("```json\n" + json.dumps(PLAN_JSON) + "\n```")) == 5


def _completion_transport(finish_reason, content="__plan__", refusal=None):
    def transport(url, headers, body, timeout):
        message = {"content": json.dumps(PLAN_JSON) if content == "__plan__" else content}
        if refusal:
            message["refusal"] = refusal
        return json.dumps({"choices": [{"finish_reason": finish_reason,
                                         "message": message}]}).encode()
    return transport


@pytest.mark.parametrize("finish_reason", ["length", "max_tokens", "content_filter",
                                           "tool_calls", "function_call"])
def test_incomplete_completion_is_not_executed_as_a_plan(finish_reason):
    # The content is a syntactically complete plan, but the server says the reply was
    # cut off / filtered / answered with tool calls: it is a fragment, not the plan.
    brain = OpenAICompatPlanner(base_url="https://h/v1", api_key="",
                                transport=_completion_transport(finish_reason))
    body = SimBody()
    ep = Runtime(body, brain).run("Put the red one in the box.")
    assert not ep.success and ep.end_reason.startswith("plan rejected")
    assert finish_reason in ep.end_reason
    assert body.world.events == []


@pytest.mark.parametrize("finish_reason", ["stop", None])
def test_complete_completion_still_plans(finish_reason):
    brain = OpenAICompatPlanner(base_url="https://h/v1", api_key="",
                                transport=_completion_transport(finish_reason))
    plan = brain.plan("Put the red one in the box.", SimBody().observe(), [])
    assert [c.skill for c in plan] == ["detect", "walk_toward", "grab", "walk_toward", "release"]


def test_refusal_is_named_instead_of_a_parse_error():
    brain = OpenAICompatPlanner(base_url="https://h/v1", api_key="",
                                transport=_completion_transport("stop", content=None,
                                                                refusal="I cannot help with that."))
    with pytest.raises(ValueError, match="refused"):
        brain.plan("Wave.", SimBody().observe(), [])
