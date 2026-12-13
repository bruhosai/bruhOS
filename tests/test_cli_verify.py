import json
from pathlib import Path

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.cli import main
from bruhos.runtime import Runtime
from bruhos.sim.kinematic import SimBody
from bruhos.trace import LocalSink


def _trace(tmp_path):
    ep = Runtime(SimBody(), RulesPlanner()).run("Wave hello.")
    return Path(LocalSink(tmp_path).emit(ep)["path"])


def test_verify_intact_trace(tmp_path, capsys):
    d = _trace(tmp_path)
    assert main(["verify", str(d)]) == 0
    assert capsys.readouterr().out.startswith("OK")


@pytest.mark.parametrize("corrupt", ["missing_field", "invalid_json", "truncated_step", "missing_steps"])
def test_verify_unreadable_trace_is_tampered_not_a_crash(tmp_path, capsys, corrupt):
    d = _trace(tmp_path)
    if corrupt == "missing_field":
        header = json.loads((d / "episode.json").read_text())
        del header["instruction"]
        (d / "episode.json").write_text(json.dumps(header))
    elif corrupt == "invalid_json":
        (d / "episode.json").write_text("{not json")
    elif corrupt == "truncated_step":
        lines = (d / "steps.jsonl").read_text().splitlines()
        (d / "steps.jsonl").write_text("\n".join(lines[:-1] + [lines[-1][:20]]) + "\n")
    else:
        (d / "steps.jsonl").unlink()
    assert main(["verify", str(d)]) == 2
    assert capsys.readouterr().out.startswith("TAMPERED")


def test_verify_missing_directory_is_not_tampered(tmp_path, capsys):
    assert main(["verify", str(tmp_path / "nope")]) == 2
    out = capsys.readouterr()
    assert "TAMPERED" not in out.out
    assert "nope" in out.err
