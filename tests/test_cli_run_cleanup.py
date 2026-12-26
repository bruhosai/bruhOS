"""`bruhos run` cleanup failures must not mask the episode result.

The body is hardware (camera/IMU/bridge socket); its close() can fail, and
the trace flush can fail too. Either failure in the finally block used to
replace the episode outcome: a successful run died with a traceback and no
summary, and a failing flush meant body.close() was never reached.
"""

from __future__ import annotations

import argparse
from types import SimpleNamespace

import bruhos.cli as cli
import bruhos.runtime as runtime_mod
import bruhos.trace as trace_mod


class _Body:
    name = "fake"

    def __init__(self, close_error: Exception | None = None):
        self.close_error = close_error
        self.closed = False

    def close(self):
        self.closed = True
        if self.close_error is not None:
            raise self.close_error


def _args(tmp_path):
    return argparse.Namespace(
        config=None, body="sim", brain=None, traces=str(tmp_path),
        fall_prob=0.0, seed=0, instruction="Wave hello.",
    )


def _install(monkeypatch, body, *, success=True):
    ep = SimpleNamespace(
        steps=[], episode_id="ep1", success=success,
        end_reason="done" if success else "failed",
        falls=0, recoveries=0, trace_root="root1",
    )

    class FakeRuntime:
        def __init__(self, *_a, **_k):
            pass

        def run(self, _instruction):
            return ep

        def stop(self):
            pass

    monkeypatch.setattr(cli, "_body", lambda *_a, **_k: body)
    monkeypatch.setattr(cli, "_brain", lambda *_a, **_k: object())
    monkeypatch.setattr(runtime_mod, "Runtime", FakeRuntime)
    return ep


def test_body_close_failure_keeps_success_exit_code(monkeypatch, tmp_path, capsys):
    body = _Body(close_error=RuntimeError("camera release failed"))
    _install(monkeypatch, body, success=True)

    assert cli.cmd_run(_args(tmp_path)) == 0
    out = capsys.readouterr()
    assert '"episode_id": "ep1"' in out.out
    assert "camera release failed" in out.err


def test_flush_failure_still_closes_body(monkeypatch, tmp_path, capsys):
    body = _Body()
    _install(monkeypatch, body, success=True)

    class BadSinks:
        receipts = []

        def __init__(self, _sinks):
            pass

        def flush(self, _timeout=None):
            raise RuntimeError("sink thread died")

    monkeypatch.setattr(trace_mod, "SinkDispatcher", BadSinks)

    assert cli.cmd_run(_args(tmp_path)) == 0
    assert body.closed
    assert "sink thread died" in capsys.readouterr().err
