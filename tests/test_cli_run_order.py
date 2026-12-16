"""cmd_run must validate the brain before constructing a hardware body.

TonyPiBody.__init__ loads the SDK and opens the camera/IMU, and
ElizaBridgeBody.__init__ connects its websocket. Building the body first
means a typo'd --brain (no argparse choices) still initialises hardware,
a hardware failure masks the real "unknown brain" error, and the body is
never close()d because _brain raises before the try/finally.
"""

import argparse

import pytest

from bruhos import cli


def _args(**over):
    base = dict(config=None, body="tonypi", brain="rules", fall_prob=0.0,
                seed=0, traces=None, instruction="Wave hello.")
    return argparse.Namespace(**{**base, **over})


def test_unknown_brain_never_builds_body(monkeypatch):
    built = []
    monkeypatch.setattr(cli, "_body", lambda *a: built.append(a))
    with pytest.raises(ValueError, match="unknown brain"):
        cli.cmd_run(_args(brain="typo-brain"))
    assert built == []


def test_brain_is_built_before_body(monkeypatch):
    order = []

    class FakeBody:
        def close(self):
            order.append("close")

    class FakeEpisode:
        steps, episode_id, success = [], "ep-test", True
        end_reason, falls, recoveries, trace_root = "completed", 0, 0, "root"

    class FakeRuntime:
        def __init__(self, body, brain, sinks):
            order.append("runtime")

        def run(self, instruction):
            return FakeEpisode()

    class FakeSinks:
        receipts = []

        def __init__(self, sinks):
            pass

        def flush(self, timeout):
            pass

    monkeypatch.setattr(cli, "_brain", lambda *a: order.append("brain") or object())
    monkeypatch.setattr(cli, "_body", lambda *a: order.append("body") or FakeBody())
    monkeypatch.setattr("bruhos.runtime.Runtime", FakeRuntime)
    monkeypatch.setattr("bruhos.trace.SinkDispatcher", FakeSinks)
    monkeypatch.setattr("bruhos.trace.LocalSink", lambda root: object())

    assert cli.cmd_run(_args()) == 0
    assert order == ["brain", "body", "runtime", "close"]
