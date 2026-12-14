"""Unknown [trace] keys are rejected instead of silently dropping the setting.

Hand-traced on base: cmd_run read the section with .get("root", "traces"),
so ``[trace] roots = "/var/traces"`` loaded fine and the episode was
written to the default ``traces`` directory — the operator's configured
root was dropped with no signal, and the dashboard pointed at the
configured path showed no activity.
"""

import pytest

from bruhos.cli import main


def _config(tmp_path, trace_lines):
    cfg = tmp_path / "cfg.toml"
    cfg.write_text("[trace]\n" + trace_lines)
    return str(cfg)


@pytest.mark.parametrize("trace_lines", [
    'roots = "elsewhere"\n',        # meant root: trace went to ./traces instead
    'sink = ["local"]\n',           # meant sinks
    'root = "elsewhere"\nrot = "x"\n',
])
def test_unknown_trace_key_is_rejected_before_any_trace_is_written(tmp_path, monkeypatch, trace_lines):
    monkeypatch.chdir(tmp_path)
    with pytest.raises(SystemExit, match=r"unknown key\(s\) in \[trace\]"):
        main(["run", "Wave hello.", "--config", _config(tmp_path, trace_lines)])
    assert not (tmp_path / "traces").exists()
    assert not (tmp_path / "elsewhere").exists()


def test_shipped_trace_keys_still_run_and_write_under_root(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    root = tmp_path / "my-traces"
    cfg = _config(tmp_path, f'root = "{root}"\nsinks = ["local"]\n')
    assert main(["run", "Wave hello.", "--config", cfg]) == 0
    assert list(root.glob("*/episode.json"))


def test_no_trace_section_still_uses_traces_flag(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    root = tmp_path / "flag-traces"
    assert main(["run", "Wave hello.", "--traces", str(root)]) == 0
    assert list(root.glob("*/episode.json"))
