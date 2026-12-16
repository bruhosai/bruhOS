"""SIGHUP (terminal hangup) during `bruhos run` must halt and clean up."""
import argparse
import os
import signal

import pytest

import bruhos.cli as cli

pytestmark = pytest.mark.skipif(not hasattr(signal, "SIGHUP"), reason="no SIGHUP")


def test_hangup_guard_raises_and_restores_previous_handler():
    calls = []
    previous = signal.getsignal(signal.SIGHUP)
    with pytest.raises(cli._TerminalHangup):
        with cli._hangup_guard(lambda: calls.append("stop")):
            os.kill(os.getpid(), signal.SIGHUP)
    assert calls == ["stop"]
    assert signal.getsignal(signal.SIGHUP) is previous


def test_cmd_run_hangup_halts_closes_and_returns_129(tmp_path, monkeypatch):
    events = []

    class Body:
        name = "fake"

        def halt(self):
            events.append("halt")

        def close(self):
            events.append("close")

    class Runtime:
        def __init__(self, body, brain, sinks):
            self.body = body

        def stop(self):
            self.body.halt()

        def run(self, instruction):
            os.kill(os.getpid(), signal.SIGHUP)
            raise AssertionError("hangup should have unwound run()")

    monkeypatch.setattr("bruhos.runtime.Runtime", Runtime)
    monkeypatch.setattr(cli, "_body", lambda *a: Body())
    monkeypatch.setattr(cli, "_brain", lambda *a: object())
    args = argparse.Namespace(
        config=None, body="sim", fall_prob=0.0, seed=0,
        traces=str(tmp_path / "traces"), brain=None, instruction="wave",
    )
    assert cli.cmd_run(args) == 129
    assert events == ["halt", "close"]
