"""Regression tests for TonyPi camera frame wiring into vision brains (#864)."""

from __future__ import annotations

import argparse
import base64
import sys
import types
from types import SimpleNamespace

import pytest

from bruhos import cli
from bruhos.body.tonypi import TonyPiBody
from bruhos.brain.adapters.lfm3_omni import LFM3OmniPlanner
from bruhos.brain.adapters.qwen_vl import QwenVLPlanner
from bruhos.brain.adapters.rules import RulesPlanner


class _FakeCap:
    def __init__(self, frames):
        self._frames = list(frames)
        self.released = False

    def read(self):
        if not self._frames:
            return False, None
        return self._frames.pop(0)

    def release(self):
        self.released = True


class _FakeDetector:
    def detect(self, frame):
        return []


class _FakeLine:
    def read(self, frame):
        from bruhos.schemas import LineReading
        return LineReading()


class _FakeBuf:
    def __init__(self, payload: bytes):
        self._payload = payload

    def tobytes(self) -> bytes:
        return self._payload


def _make_tonypi_stub(frames) -> TonyPiBody:
    body = TonyPiBody.__new__(TonyPiBody)
    body.name = "tonypi"
    body.turn_step_deg = 15.0
    body.actions = {}
    body.agc = SimpleNamespace()
    body.action_path = None
    body.frame = 0
    body.holding = None
    body._last_seen = {}
    body._last_frame = None
    body.cap = _FakeCap(frames)
    body.detector = _FakeDetector()
    body.line = _FakeLine()
    body.imu = None
    return body


def test_tonypi_frame_jpeg_encodes_last_observed_frame(monkeypatch):
    raw_frame = object()
    seen_frames = []

    fake_cv2 = types.ModuleType("cv2")

    def fake_imencode(ext, img):
        assert ext == ".jpg"
        seen_frames.append(img)
        return True, _FakeBuf(b"\xff\xd8\xffFAKEJPEG")

    fake_cv2.imencode = fake_imencode
    monkeypatch.setitem(sys.modules, "cv2", fake_cv2)

    body = _make_tonypi_stub([(True, raw_frame)])
    assert body.frame_jpeg() is None

    body.observe()
    jpeg = body.frame_jpeg()
    assert jpeg == b"\xff\xd8\xffFAKEJPEG"
    assert seen_frames == [raw_frame]


def test_tonypi_clears_stale_frame_on_read_failure_and_close(monkeypatch):
    fake_cv2 = types.ModuleType("cv2")
    fake_cv2.imencode = lambda ext, img: (True, _FakeBuf(b"\xff\xd8OK"))
    monkeypatch.setitem(sys.modules, "cv2", fake_cv2)

    body = _make_tonypi_stub([(True, object()), (False, None), (True, object())])
    body.observe()
    assert body.frame_jpeg() == b"\xff\xd8OK"

    # Read failure must clear _last_frame so stale image is never served
    body.observe()
    assert body.frame_jpeg() is None

    # Re-populate then close() must also clear _last_frame
    body.observe()
    assert body.frame_jpeg() == b"\xff\xd8OK"
    body.close()
    assert body.cap.released is True
    assert body.frame_jpeg() is None


def test_tonypi_frame_jpeg_returns_none_on_encode_failure(monkeypatch):
    fake_cv2 = types.ModuleType("cv2")
    fake_cv2.imencode = lambda ext, img: (False, None)
    monkeypatch.setitem(sys.modules, "cv2", fake_cv2)

    body = _make_tonypi_stub([(True, object())])
    body.observe()
    assert body.frame_jpeg() is None

    def boom(ext, img):
        raise RuntimeError("cv2 error")

    fake_cv2.imencode = boom
    assert body.frame_jpeg() is None


def test_cli_wires_tonypi_frame_jpeg_into_vision_brains(monkeypatch, tmp_path):
    fake_cv2 = types.ModuleType("cv2")
    fake_cv2.imencode = lambda ext, img: (True, _FakeBuf(b"\xff\xd8LIVE"))
    monkeypatch.setitem(sys.modules, "cv2", fake_cv2)

    for planner_cls in (QwenVLPlanner, LFM3OmniPlanner):
        body = _make_tonypi_stub([(True, object())])
        brain = planner_cls()
        assert brain.frame_provider is None

        captured = {}

        class _FakeRuntime:
            def __init__(self, b, br, sinks):
                captured["body"] = b
                captured["brain"] = br

            def run(self, instruction):
                obs = captured["body"].observe()
                captured["content"] = captured["brain"].user_content(instruction, obs)
                return SimpleNamespace(
                    episode_id="ep-1",
                    success=True,
                    end_reason="done",
                    falls=0,
                    recoveries=0,
                    trace_root="0" * 64,
                    steps=[],
                )

        monkeypatch.setattr(cli, "_body", lambda *a, **kw: body)
        monkeypatch.setattr(cli, "_brain", lambda *a, **kw: brain)
        import bruhos.runtime as rt_mod
        monkeypatch.setattr(rt_mod, "Runtime", _FakeRuntime)

        args = argparse.Namespace(
            instruction="Wave hello.",
            body="tonypi",
            brain=brain.name,
            config=None,
            traces=str(tmp_path),
            fall_prob=0.0,
            seed=0,
        )
        rc = cli.cmd_run(args)
        assert rc == 0
        assert captured["brain"].frame_provider == body.frame_jpeg
        # Verify the wired provider actually produced the base64 JPEG data URL
        content = captured["content"]
        assert isinstance(content, list)
        expected_url = "data:image/jpeg;base64," + base64.b64encode(b"\xff\xd8LIVE").decode()
        assert content[0]["image_url"]["url"] == expected_url


def test_cli_preserves_explicit_provider_and_leaves_other_brains_untouched(monkeypatch, tmp_path):
    custom_provider = lambda: b"\xff\xd8CUSTOM"
    body = _make_tonypi_stub([(True, object())])
    brain = QwenVLPlanner(frame_provider=custom_provider)

    captured = {}

    class _FakeRuntime:
        def __init__(self, b, br, sinks):
            captured["brain"] = br

        def run(self, instruction):
            return SimpleNamespace(
                episode_id="ep-2",
                success=True,
                end_reason="done",
                falls=0,
                recoveries=0,
                trace_root="0" * 64,
                steps=[],
            )

    monkeypatch.setattr(cli, "_body", lambda *a, **kw: body)
    monkeypatch.setattr(cli, "_brain", lambda *a, **kw: brain)
    import bruhos.runtime as rt_mod
    monkeypatch.setattr(rt_mod, "Runtime", _FakeRuntime)

    args = argparse.Namespace(
        instruction="Wave hello.",
        body="tonypi",
        brain="qwen_vl",
        config=None,
        traces=str(tmp_path),
        fall_prob=0.0,
        seed=0,
    )
    assert cli.cmd_run(args) == 0
    assert captured["brain"].frame_provider is custom_provider

    # Non-vision brain (RulesPlanner) stays untouched
    rules_brain = RulesPlanner()
    monkeypatch.setattr(cli, "_brain", lambda *a, **kw: rules_brain)
    assert cli.cmd_run(args) == 0
    assert not hasattr(captured["brain"], "frame_provider")
