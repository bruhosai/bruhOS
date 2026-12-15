"""BRUHOS_LLM_* must reach the qwen_vl / lfm3_omni adapters, not just openai.

The README documents `export BRUHOS_LLM_BASE_URL=http://<gpu-host>:8000/v1`
followed by `--brain qwen_vl`, but both subclasses passed their local
defaults straight to OpenAICompatPlanner, so the environment was never
consulted and requests silently went to 127.0.0.1.
"""

import os
from unittest.mock import patch

from bruhos.brain.adapters.lfm3_omni import LFM3OmniPlanner
from bruhos.brain.adapters.qwen_vl import QwenVLPlanner

ENV = {"BRUHOS_LLM_BASE_URL": "http://gpu-host:8000/v1", "BRUHOS_LLM_MODEL": "custom-model"}


def test_env_reaches_qwen_and_lfm3():
    with patch.dict(os.environ, ENV):
        for cls in (QwenVLPlanner, LFM3OmniPlanner):
            planner = cls()
            assert planner.base_url == "http://gpu-host:8000/v1", cls.__name__
            assert planner.model == "custom-model", cls.__name__


def test_adapter_defaults_kept_without_env():
    with patch.dict(os.environ, {}, clear=False):
        os.environ.pop("BRUHOS_LLM_BASE_URL", None)
        os.environ.pop("BRUHOS_LLM_MODEL", None)
        qwen, lfm3 = QwenVLPlanner(), LFM3OmniPlanner()
    assert (qwen.base_url, qwen.model) == ("http://127.0.0.1:8000/v1", "Qwen/Qwen2.5-VL-7B-Instruct")
    assert (lfm3.base_url, lfm3.model) == ("http://127.0.0.1:8080/v1", "LiquidAI/LFM3-Omni-2B-GGUF")


def test_explicit_args_beat_env():
    with patch.dict(os.environ, ENV):
        planner = QwenVLPlanner(base_url="http://explicit:9000/v1", model="explicit-model")
    assert planner.base_url == "http://explicit:9000/v1"
    assert planner.model == "explicit-model"


if __name__ == "__main__":
    test_env_reaches_qwen_and_lfm3()
    test_adapter_defaults_kept_without_env()
    test_explicit_args_beat_env()
    print("3 passed")
