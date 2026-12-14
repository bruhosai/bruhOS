"""brain_version is persisted in every episode header, so it must identify the endpoint that ran."""

import json

from bruhos.brain.adapters.openai import OpenAICompatPlanner
from bruhos.brain.adapters.qwen_vl import QwenVLPlanner
from bruhos.runtime import Runtime
from bruhos.sim.kinematic import SimBody


def test_same_model_on_different_endpoints_has_different_brain_version():
    local = OpenAICompatPlanner(base_url="http://127.0.0.1:8000/v1", model="shared-model", api_key="")
    remote = OpenAICompatPlanner(base_url="https://api.example.com/v1", model="shared-model", api_key="key")
    assert local.version != remote.version
    assert "127.0.0.1:8000" in local.version
    assert "api.example.com" in remote.version


def test_brain_version_never_carries_url_credentials():
    planner = OpenAICompatPlanner(
        base_url="https://user:secret@api.example.com:8443/v1?api_key=query-secret#frag",
        model="shared-model",
        api_key="key",
    )
    assert "secret" not in planner.version
    assert "user" not in planner.version
    assert "api.example.com:8443/v1" in planner.version


def test_qwen_version_keeps_planner_name_and_endpoint():
    planner = QwenVLPlanner(base_url="http://127.0.0.1:9000/v1", model="qwen-model")
    assert planner.version.startswith("qwen_vl:qwen-model@")
    assert "127.0.0.1:9000" in planner.version


def test_runtime_persists_endpoint_in_episode_brain_version():
    def transport(url, headers, body, timeout):
        return json.dumps({"choices": [{"message": {"content": '{"plan": [{"skill": "wave", "args": {}}]}'}}]}).encode()

    planner = OpenAICompatPlanner(
        base_url="http://127.0.0.1:8000/v1", model="shared-model", api_key="", transport=transport
    )
    ep = Runtime(SimBody(), planner).run("Wave hello.")
    assert ep.success
    assert ep.brain_version == planner.version
    assert "127.0.0.1:8000" in ep.header()["brain_version"]
