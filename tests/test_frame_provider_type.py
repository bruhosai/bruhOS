import pytest

from bruhos.brain.adapters.lfm3_omni import LFM3OmniPlanner
from bruhos.brain.adapters.qwen_vl import QwenVLPlanner
from bruhos.schemas import Observation


@pytest.mark.parametrize("planner_cls", [QwenVLPlanner, LFM3OmniPlanner])
def test_frame_provider_must_return_bytes(planner_cls):
    planner = planner_cls(frame_provider=lambda: "not-jpeg-bytes")
    with pytest.raises(TypeError, match="frame_provider must return JPEG bytes"):
        planner.user_content("wave", Observation(t=0.0, frame=1))
