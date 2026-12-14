import pytest

from bruhos.cli import _trace_sinks, main
from bruhos.trace import ChainSink, IpfsSink, LocalSink


def _kinds(dispatcher):
    try:
        return [type(s) for s in dispatcher.sinks]
    finally:
        dispatcher.close()


def test_no_trace_config_defaults_to_local_sink(tmp_path):
    d = _trace_sinks({}, str(tmp_path))
    assert _kinds(d) == [LocalSink]


def test_empty_sinks_list_writes_nothing(tmp_path):
    cfg = {"trace": {"root": str(tmp_path / "traces"), "sinks": []}}
    assert _kinds(_trace_sinks(cfg)) == []


def test_ipfs_sink_is_honored_without_local(tmp_path):
    cfg = {"trace": {"root": str(tmp_path), "sinks": ["ipfs"],
                     "ipfs_api": "http://127.0.0.1:5002"}}
    d = _trace_sinks(cfg)
    try:
        assert [type(s) for s in d.sinks] == [IpfsSink]
        assert d.sinks[0].api == "http://127.0.0.1:5002"
    finally:
        d.close()


def test_local_and_chain_sinks_are_honored_in_order(tmp_path):
    cfg = {"trace": {"root": str(tmp_path), "sinks": ["local", "chain", "local"]}}
    assert _kinds(_trace_sinks(cfg)) == [LocalSink, ChainSink]


def test_unknown_sink_is_refused():
    with pytest.raises(SystemExit, match="unknown trace sink"):
        _trace_sinks({"trace": {"sinks": ["bogus"]}})


def test_sinks_must_be_a_list_of_names():
    with pytest.raises(SystemExit, match="sinks must be a list"):
        _trace_sinks({"trace": {"sinks": "local"}})


def test_run_with_empty_sinks_creates_no_trace_dir(tmp_path):
    traces = tmp_path / "traces"
    config = tmp_path / "config.toml"
    config.write_text(f'[trace]\nroot = "{traces}"\nsinks = []\n')
    assert main(["run", "Wave hello.", "--config", str(config)]) == 0
    assert not traces.exists()


def test_run_with_unknown_sink_is_refused(tmp_path):
    config = tmp_path / "config.toml"
    config.write_text('[trace]\nsinks = ["bogus"]\n')
    with pytest.raises(SystemExit, match="unknown trace sink"):
        main(["run", "Wave hello.", "--config", str(config)])
