"""Vision planners bound the camera frame they embed in the HTTP request."""

import json

import pytest

from bruhos.brain.adapters.lfm3_omni import LFM3OmniPlanner
from bruhos.brain.adapters.openai import MAX_FRAME_BYTES
from bruhos.brain.adapters.qwen_vl import QwenVLPlanner
from bruhos.sim.kinematic import SimBody


def _planner(cls, frame, sent):
    def transport(url, headers, body, timeout):
        sent.append(body)
        return json.dumps({"choices": [{"message": {"content": '{"plan": []}'}}]}).encode()
    return cls(frame_provider=lambda: frame, transport=transport)


@pytest.mark.parametrize("cls", [QwenVLPlanner, LFM3OmniPlanner])
def test_oversized_frame_is_rejected_before_any_request(cls):
    sent = []
    planner = _planner(cls, b"\xff\xd8" + b"x" * MAX_FRAME_BYTES, sent)
    with pytest.raises(ValueError, match="camera frame"):
        planner.plan("Wave.", SimBody().observe(), [])
    assert sent == []


@pytest.mark.parametrize("cls", [QwenVLPlanner, LFM3OmniPlanner])
def test_frame_at_the_limit_still_plans(cls):
    sent = []
    planner = _planner(cls, b"\xff\xd8" + b"x" * (MAX_FRAME_BYTES - 2), sent)
    assert planner.plan("Wave.", SimBody().observe(), []) == []
    assert len(sent) == 1
