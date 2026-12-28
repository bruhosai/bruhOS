"""The shipped configs carry ``[trace] sinks = [...]``; cmd_run must honour it.

On base, cmd_run always built a LocalSink, so ``sinks = []`` still wrote a
trace directory and ``sinks = ["ipfs"]`` silently wrote locally instead of
publishing to IPFS. A config key the program ships must not be ignored.
"""

import argparse

import pytest

from bruhos.cli import cmd_run


def _run(tmp_path, trace_toml):
    cfg = tmp_path / "config.toml"
    cfg.write_text(trace_toml)
    traces = tmp_path / "traces"
    args = argparse.Namespace(
        instruction="Wave hello.", config=str(cfg), body="sim", brain=None,
        traces=str(traces), fall_prob=0.0, seed=0,
    )
    return cmd_run(args), traces


def test_empty_sinks_list_writes_no_local_trace(tmp_path):
    code, traces = _run(tmp_path, "[trace]\nsinks = []\n")
    assert code == 0
    assert not traces.exists()


def test_local_sink_still_writes_when_configured(tmp_path):
    code, traces = _run(tmp_path, '[trace]\nsinks = ["local"]\n')
    assert code == 0
    assert list(traces.glob("*/episode.json"))


def test_unknown_sink_is_a_config_error_not_a_silent_local_write(tmp_path):
    with pytest.raises(SystemExit, match="unknown trace sink"):
        _run(tmp_path, '[trace]\nsinks = ["bogus"]\n')
    assert not (tmp_path / "traces").exists()
