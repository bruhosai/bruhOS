"""The CLI must wire the TonyPi camera frame into vision brains.

Qwen-VL / LFM3-Omni attach ``frame_provider()`` JPEG bytes when a provider is
set, and the shipped TonyPi Pro config enables both the camera and the
``qwen_vl`` brain -- but nothing ever set the provider, and ``TonyPiBody``
discarded every frame after detection, so the documented camera frame never
reached the planner on the CLI path.
"""

import sys
import types
from argparse import Namespace

import bruhos.cli as cli
from bruhos.body.tonypi import TonyPiBody
from bruhos.schemas import LineReading


class _FakeBuf:
    def tobytes(self):
        return b"\xff\xd8jpeg-bytes"


def _body_without_hardware():
    body = TonyPiBody.__new__(TonyPiBody)
    body.cap = body.detector = body.line = body.imu = None
    body.frame = 0
    body.holding = None
    body._last_frame = None
    return body


def test_frame_jpeg_encodes_the_last_observed_frame(monkeypatch):
    seen = {}

    def imencode(ext, frame):
        seen["ext"], seen["frame"] = ext, frame
        return True, _FakeBuf()

    monkeypatch.setitem(sys.modules, "cv2", types.SimpleNamespace(imencode=imencode))
    body = _body_without_hardware()
    frame = object()
    body._last_frame = frame
    assert body.frame_jpeg() == b"\xff\xd8jpeg-bytes"
    assert seen == {"ext": ".jpg", "frame": frame}


def test_frame_jpeg_is_none_without_a_frame_or_on_encode_failure(monkeypatch):
    monkeypatch.setitem(sys.modules, "cv2",
                        types.SimpleNamespace(imencode=lambda ext, frame: (False, None)))
    body = _body_without_hardware()
    assert body.frame_jpeg() is None
    body._last_frame = object()
    assert body.frame_jpeg() is None


def test_observe_keeps_the_frame_it_detected_on_and_clears_it_on_read_failure():
    body = _body_without_hardware()
    frame = object()
    body.cap = types.SimpleNamespace(read=lambda: (True, frame))
    body.detector = types.SimpleNamespace(detect=lambda f: [])
    body.line = types.SimpleNamespace(read=lambda f: LineReading())
    body.observe()
    assert body._last_frame is frame

    body.cap = types.SimpleNamespace(read=lambda: (False, None))
    body.observe()
    assert body._last_frame is None


class _FakeBody:
    def __init__(self):
        self.closed = False

    def frame_jpeg(self):
        return b"\xff\xd8jpeg-bytes"

    def close(self):
        self.closed = True


class _FakeBrain:
    def __init__(self, frame_provider=None):
        self.frame_provider = frame_provider


class _FakeEpisode:
    steps = []
    success = True
    episode_id = "ep-test"
    end_reason = "completed"
    falls = 0
    recoveries = 0
    trace_root = "0" * 64


def _run_cli(monkeypatch, body, brain):
    captured = {}

    class FakeRuntime:
        def __init__(self, body_, brain_, sinks):
            captured["body"], captured["brain"] = body_, brain_

        def run(self, instruction):
            return _FakeEpisode()

    class FakeDispatcher:
        receipts = []

        def __init__(self, sinks):
            pass

        def flush(self, timeout):
            return True

    monkeypatch.setattr(cli, "_load_config", lambda path: {})
    monkeypatch.setattr(cli, "_body", lambda name, cfg, fall_prob, seed: body)
    monkeypatch.setattr(cli, "_brain", lambda name, cfg: brain)
    monkeypatch.setattr("bruhos.runtime.Runtime", FakeRuntime)
    monkeypatch.setattr("bruhos.trace.LocalSink", lambda root: object())
    monkeypatch.setattr("bruhos.trace.SinkDispatcher", FakeDispatcher)
    args = Namespace(config=None, body="tonypi", brain="qwen_vl", instruction="Wave hello.",
                     fall_prob=0.0, seed=0, traces=None)
    assert cli.cmd_run(args) == 0
    return captured


def test_cmd_run_wires_body_frame_into_vision_brain(monkeypatch):
    body, brain = _FakeBody(), _FakeBrain()
    _run_cli(monkeypatch, body, brain)
    assert brain.frame_provider == body.frame_jpeg
    assert brain.frame_provider() == b"\xff\xd8jpeg-bytes"


def test_cmd_run_keeps_an_explicit_frame_provider(monkeypatch):
    explicit = lambda: b"explicit"  # noqa: E731
    body, brain = _FakeBody(), _FakeBrain(frame_provider=explicit)
    _run_cli(monkeypatch, body, brain)
    assert brain.frame_provider is explicit
