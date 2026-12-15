"""A frame's JPEG byte size does not bound its decoded size.

A solid-colour 8000x8000 frame is ~1 MB on the wire but 64 Mpx (~183 MiB of
RGB) once the vision server decodes it. The planners must reject frames
whose SOF header declares absurd dimensions before sending anything, while
ordinary frames (and bytes with no parseable SOF, as before) still attach.
"""

import json

from bruhos.brain.adapters.lfm3_omni import LFM3OmniPlanner
from bruhos.brain.adapters.qwen_vl import MAX_FRAME_PIXELS, QwenVLPlanner
from bruhos.sim.kinematic import SimBody


def _jpeg_header(width, height):
    """SOI + APP0 + SOF0 declaring width x height + EOI (header only)."""
    app0 = b"\xff\xe0" + (16).to_bytes(2, "big") + b"JFIF\x00\x01\x01\x00\x00\x01\x00\x01\x00\x00"
    sof0 = (b"\xff\xc0" + (17).to_bytes(2, "big") + b"\x08"
            + height.to_bytes(2, "big") + width.to_bytes(2, "big")
            + b"\x03\x01\x22\x00\x02\x11\x01\x03\x11\x01")
    return b"\xff\xd8" + app0 + sof0 + b"\xff\xd9"


def _transport(captured):
    def transport(url, headers, body, timeout):
        captured.append(body)
        return json.dumps({"choices": [{"message": {"content": '{"plan": []}'}}]}).encode()
    return transport


def _assert_rejected(planner, captured):
    try:
        planner.plan("Wave.", SimBody().observe(), [])
    except ValueError as e:
        assert "8000x8000" in str(e)
    else:
        raise AssertionError("oversize frame was not rejected")
    assert captured == []  # nothing reached the server


def test_qwen_vl_rejects_oversize_frame_dimensions():
    cap = []
    _assert_rejected(
        QwenVLPlanner(transport=_transport(cap), frame_provider=lambda: _jpeg_header(8000, 8000)), cap)


def test_lfm3_omni_rejects_oversize_frame_dimensions():
    cap = []
    _assert_rejected(
        LFM3OmniPlanner(transport=_transport(cap), frame_provider=lambda: _jpeg_header(8000, 8000)), cap)


def test_frame_at_the_pixel_limit_still_attaches():
    cap = []
    side = int(MAX_FRAME_PIXELS ** 0.5)
    QwenVLPlanner(transport=_transport(cap),
                  frame_provider=lambda: _jpeg_header(side, side)).plan("Wave.", SimBody().observe(), [])
    content = json.loads(cap[0])["messages"][-1]["content"]
    assert content[0]["type"] == "image_url"
    assert content[0]["image_url"]["url"].startswith("data:image/jpeg;base64,")


def test_ordinary_and_unparseable_frames_still_attach():
    for frame in (_jpeg_header(640, 480), b"\xff\xd8jpeg"):
        cap = []
        QwenVLPlanner(transport=_transport(cap),
                      frame_provider=lambda f=frame: f).plan("Wave.", SimBody().observe(), [])
        content = json.loads(cap[0])["messages"][-1]["content"]
        assert content[0]["type"] == "image_url"
