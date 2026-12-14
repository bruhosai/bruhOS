"""Qwen-VL planner served locally, e.g. ``vllm serve Qwen/Qwen2.5-VL-7B-Instruct``.

Same schema as the OpenAI adapter; optionally attaches one camera frame as an image part.
The observation JSON stays the primary input — the frame is context, not the control signal.
"""

from __future__ import annotations

import base64
import json
import logging
from typing import Any, Callable

from bruhos.schemas import Observation

from .openai import OpenAICompatPlanner

log = logging.getLogger(__name__)


class QwenVLPlanner(OpenAICompatPlanner):
    name = "qwen_vl"

    def __init__(self, base_url: str = "http://127.0.0.1:8000/v1", model: str = "Qwen/Qwen2.5-VL-7B-Instruct",
                 api_key: str = "EMPTY", frame_provider: Callable[[], bytes | None] | None = None, **kw: Any):
        super().__init__(base_url=base_url, model=model, api_key=api_key, **kw)
        self.frame_provider = frame_provider

    def _frame_url(self) -> str | None:
        """The camera frame as a data URL, or None when there is no usable frame.

        The frame is context, not the control signal, so a provider that
        raises (camera glitch, encode failure) or returns a non-bytes
        value degrades planning to the observation alone instead of
        failing the episode as a brain error.
        """
        if not self.frame_provider:
            return None
        try:
            jpeg = self.frame_provider()
            if not jpeg:
                return None
            return "data:image/jpeg;base64," + base64.b64encode(jpeg).decode()
        except Exception as e:
            log.warning("frame provider failed (%s); planning from observation only", e)
            return None

    def user_content(self, instruction: str, obs: Observation) -> Any:
        text = json.dumps({"instruction": instruction, "observation": obs.to_dict()})
        url = self._frame_url()
        if url is None:
            return text
        return [{"type": "image_url", "image_url": {"url": url}}, {"type": "text", "text": text}]
