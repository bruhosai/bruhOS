"""Regression: the skipped count is a lower bound once the page is full."""

import json

from bruhos.brain import make_planner
from bruhos.dashboard import status_data
from bruhos.runtime import Runtime
from bruhos.sim.kinematic import SimBody
from bruhos.trace import TraceWriter


def test_skipped_is_lower_bound_when_older_episodes_are_unexamined(tmp_path):
    ep = Runtime(SimBody(), make_planner("rules")).run("Wave hello.")
    for index in range(12):
        ep.episode_id = f"episode-{index}"
        ep.started_at = index + 1
        TraceWriter(tmp_path).write(ep)
    # Header parses with a valid timestamp, so the first pass counts it as a
    # candidate; its broken steps are only found by loading it, which the
    # twelve-episode page never does because it is the oldest candidate.
    broken = tmp_path / "broken-oldest"
    broken.mkdir()
    header = ep.header()
    header["episode_id"] = "broken-oldest"
    header["started_at"] = 0
    (broken / "episode.json").write_text(json.dumps(header))
    (broken / "steps.jsonl").write_text("not json\n")

    data = status_data(tmp_path)
    assert len(data["episodes"]) == 12
    assert data["skipped"] == 0
    assert data["skipped_is_lower_bound"] is True


def test_skipped_is_exact_when_every_candidate_is_examined(tmp_path):
    data = status_data(tmp_path)
    assert data["skipped"] == 0
    assert data["skipped_is_lower_bound"] is False
