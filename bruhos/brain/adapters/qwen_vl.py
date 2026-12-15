"""Qwen-VL planner served locally, e.g. ``vllm serve Qwen/Qwen2.5-VL-7B-Instruct``.

Same schema as the OpenAI adapter; optionally attaches one camera frame as an image part.
The observation JSON stays the primary input — the frame is context, not the control signal.
"""

from __future__ import annotations

import base64
import json
from typing import Any, Callable

from bruhos.schemas import Observation

from .openai import OpenAICompatPlanner

# A frame's JPEG byte size does not bound its decoded size: a solid-colour
# 8000x8000 frame is ~1 MB on the wire but 64 Mpx (~183 MiB of RGB) once the
# vision server decodes it, before any downscale in the model processor.
# Cap the pixel count the SOF header declares (the shipped cameras are
# 640x480; this still admits a 4K frame) so a misconfigured provider cannot
# hand the server — or, for LFM3-Omni, the Pi itself — a decompression bomb.
MAX_FRAME_PIXELS = 4096 * 4096

_SOF_MARKERS = frozenset(range(0xC0, 0xD0)) - {0xC4, 0xC8, 0xCC}


def _jpeg_dimensions(data: bytes) -> tuple[int, int] | None:
    """(width, height) from the JPEG SOF segment, or None if not parseable.

    Only the header is walked; unparseable data returns None and is left for
    the server to judge, exactly as before.
    """
    if len(data) < 4 or data[:2] != b"\xff\xd8":
        return None
    i = 2
    while i + 1 < len(data):
        if data[i] != 0xFF:
            return None
        marker = data[i + 1]
        while marker == 0xFF:  # padding bytes before the marker
            i += 1
            if i + 1 >= len(data):
                return None
            marker = data[i + 1]
        if marker in (0x01, 0xD8, 0xD9) or 0xD0 <= marker <= 0xD7:
            i += 2  # standalone markers carry no length
            continue
        if marker == 0xDA or i + 4 > len(data):
            return None  # start of scan (no SOF seen) or truncated segment
        seg_len = int.from_bytes(data[i + 2:i + 4], "big")
        if seg_len < 2 or i + 2 + seg_len > len(data):
            return None
        if marker in _SOF_MARKERS:
            if seg_len < 7:
                return None
            height = int.from_bytes(data[i + 5:i + 7], "big")
            width = int.from_bytes(data[i + 7:i + 9], "big")
            return width, height
        i += 2 + seg_len
    return None


def frame_image_part(jpeg: bytes) -> dict[str, Any]:
    """The image content part for one camera frame, rejecting absurd dimensions."""
    dims = _jpeg_dimensions(jpeg)
    if dims is not None and dims[0] * dims[1] > MAX_FRAME_PIXELS:
        raise ValueError(f"camera frame is {dims[0]}x{dims[1]} ({dims[0] * dims[1]} pixels, "
                         f"limit {MAX_FRAME_PIXELS}); downscale it in the frame provider")
    url = "data:image/jpeg;base64," + base64.b64encode(jpeg).decode()
    return {"type": "image_url", "image_url": {"url": url}}


class QwenVLPlanner(OpenAICompatPlanner):
    name = "qwen_vl"

    def __init__(self, base_url: str = "http://127.0.0.1:8000/v1", model: str = "Qwen/Qwen2.5-VL-7B-Instruct",
                 api_key: str = "EMPTY", frame_provider: Callable[[], bytes | None] | None = None, **kw: Any):
        super().__init__(base_url=base_url, model=model, api_key=api_key, **kw)
        self.frame_provider = frame_provider

    def user_content(self, instruction: str, obs: Observation) -> Any:
        text = json.dumps({"instruction": instruction, "observation": obs.to_dict()})
        jpeg = self.frame_provider() if self.frame_provider else None
        if not jpeg:
            return text
        return [frame_image_part(jpeg), {"type": "text", "text": text}]
