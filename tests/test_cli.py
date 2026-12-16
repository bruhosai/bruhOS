import argparse
from pathlib import Path

import pytest

from bruhos.cli import cmd_run
from bruhos.trace.writer import TraceWriter


def test_run_exits_nonzero_when_trace_sink_fails(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # The episode itself succeeds, but the trace write fails inside the
    # sink thread, so no trace is persisted and the exit code must say so.
    def fail_write(self: TraceWriter, ep: object) -> Path:
        raise OSError("disk full")

    monkeypatch.setattr(TraceWriter, "write", fail_write)
    args = argparse.Namespace(
        instruction="Wave hello.", body="sim", brain=None, config=None,
        traces=str(tmp_path / "traces"), fall_prob=0.0, seed=0,
    )
    assert cmd_run(args) == 1
