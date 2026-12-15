"""`bruhos verify` / `bruhos lerobot` on a malformed trace: report it, never traceback.

A trace truncated by a crash mid-write (TraceWriter streams steps.jsonl line by
line) is exactly when the verification tool gets run, so an unreadable trace
must come back as TAMPERED with exit 2, not as a JSONDecodeError traceback.
"""

from pathlib import Path

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.cli import main
from bruhos.runtime import Runtime
from bruhos.sim.kinematic import SimBody
from bruhos.trace import LocalSink, load_episode, verify_episode


def _written_trace(tmp_path) -> Path:
    ep = Runtime(SimBody(), RulesPlanner()).run("Put the red one in the box.")
    return Path(LocalSink(tmp_path).emit(ep)["path"])


def test_verify_intact_trace_still_ok(tmp_path, capsys):
    d = _written_trace(tmp_path)
    assert main(["verify", str(d)]) == 0
    assert capsys.readouterr().out.startswith("OK")


def test_verify_truncated_steps_reports_tampered_not_traceback(tmp_path, capsys):
    d = _written_trace(tmp_path)
    steps = d / "steps.jsonl"
    text = steps.read_text()
    steps.write_text(text[: len(text) // 2])  # crash mid-write: last line cut in half
    assert main(["verify", str(d)]) == 2
    assert "TAMPERED" in capsys.readouterr().out


def test_verify_missing_trace_dir_reports_cleanly(tmp_path, capsys):
    assert main(["verify", str(tmp_path / "no-such-episode")]) == 2
    assert "TAMPERED" in capsys.readouterr().out


def test_verify_header_missing_field_reports_tampered(tmp_path, capsys):
    d = _written_trace(tmp_path)
    header = d / "episode.json"
    header.write_text(header.read_text().replace('"trace_root"', '"root"', 1))
    assert main(["verify", str(d)]) == 2
    assert "TAMPERED" in capsys.readouterr().out


def test_load_episode_skips_blank_lines_and_still_verifies(tmp_path):
    d = _written_trace(tmp_path)
    steps = d / "steps.jsonl"
    steps.write_text(steps.read_text() + "\n")
    assert verify_episode(load_episode(d))


def test_lerobot_unreadable_trace_reports_cleanly(tmp_path, capsys):
    d = _written_trace(tmp_path)
    (d / "steps.jsonl").write_text("{not json\n")
    assert main(["lerobot", str(d)]) == 2
    assert "unreadable" in capsys.readouterr().err
