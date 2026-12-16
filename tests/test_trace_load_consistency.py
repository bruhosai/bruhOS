"""load_episode must refuse a record whose header/indices disagree with its steps."""

import json
from pathlib import Path

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.runtime import Runtime
from bruhos.sim.kinematic import SimBody
from bruhos.trace import LocalSink, load_episode


def _written(tmp_path):
    ep = Runtime(SimBody(), RulesPlanner()).run("Put the red one in the box.")
    return Path(LocalSink(tmp_path).emit(ep)["path"]), ep


def test_consistent_record_still_loads(tmp_path):
    d, ep = _written(tmp_path)
    loaded = load_episode(d)
    assert [s.index for s in loaded.steps] == list(range(len(ep.steps)))


def test_n_steps_mismatch_is_refused(tmp_path):
    d, ep = _written(tmp_path)
    header = json.loads((d / "episode.json").read_text())
    header["n_steps"] = len(ep.steps) + 1
    (d / "episode.json").write_text(json.dumps(header))
    with pytest.raises(ValueError, match="n_steps"):
        load_episode(d)


def test_duplicate_step_index_is_refused(tmp_path):
    d, ep = _written(tmp_path)
    lines = (d / "steps.jsonl").read_text().splitlines()
    assert len(lines) >= 2
    second = json.loads(lines[1])
    second["index"] = 0
    lines[1] = json.dumps(second)
    (d / "steps.jsonl").write_text("\n".join(lines) + "\n")
    with pytest.raises(ValueError, match="step indices"):
        load_episode(d)
