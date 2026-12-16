import argparse

import bruhos.trace
from bruhos.cli import cmd_run


class _FailingDispatcher:
    def __init__(self, sinks):
        self.receipts = []

    def submit(self, ep):
        self.receipts.append((ep.episode_id, "local", "error: disk full"))

    def flush(self, timeout=None):
        return True


def test_cmd_run_fails_when_trace_sink_cannot_persist(monkeypatch, tmp_path):
    monkeypatch.setattr(bruhos.trace, "SinkDispatcher", _FailingDispatcher)
    args = argparse.Namespace(
        config=None, body="sim", brain=None, traces=str(tmp_path),
        fall_prob=0.0, seed=0, instruction="Wave hello.",
    )
    assert cmd_run(args) == 1
