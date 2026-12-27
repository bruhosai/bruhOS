"""The shipped configs declare [trace] sinks; `bruhos run` must honor, not ignore, them."""
import pytest

from bruhos import cli


def test_unknown_trace_sink_in_config_is_rejected(tmp_path):
    cfg = tmp_path / "cfg.toml"
    cfg.write_text('[trace]\nroot = "%s"\nsinks = ["bogus"]\n' % (tmp_path / "traces"))
    with pytest.raises(SystemExit, match="bogus"):
        cli.main(["run", "Wave hello.", "--config", str(cfg)])
    assert not (tmp_path / "traces").exists()


def test_trace_sinks_must_be_a_list(tmp_path):
    cfg = tmp_path / "cfg.toml"
    cfg.write_text('[trace]\nsinks = "local"\n')
    with pytest.raises(SystemExit, match="list"):
        cli.main(["run", "Wave hello.", "--config", str(cfg)])


def test_local_trace_sink_in_config_still_runs(tmp_path, capsys):
    cfg = tmp_path / "cfg.toml"
    cfg.write_text('[trace]\nroot = "%s"\nsinks = ["local"]\n' % (tmp_path / "traces"))
    assert cli.main(["run", "Wave hello.", "--config", str(cfg)]) == 0
    assert list((tmp_path / "traces").glob("*/episode.json"))
