import json

import pytest

from bruhos.schemas import Episode, Step
from bruhos.trace import TraceWriter, load_episode


def _saved(tmp_path):
    ep = Episode(episode_id="ep1", instruction="wave", brain="rules", body="sim", started_at=1.0,
                  steps=[Step(index=0, t=0.0, call={"skill": "wave", "args": {}},
                              outcome={"status": "ok"}, obs_before={})], success=False)
    return TraceWriter(tmp_path).write(ep)


def test_valid_trace_still_loads(tmp_path):
    loaded = load_episode(_saved(tmp_path))
    assert loaded.success is False and loaded.steps[0].kind == "skill"


@pytest.mark.parametrize("field,value", [("success", "false"), ("falls", "0"), ("plan", {}),
                                         ("started_at", "1.0"), ("ended_at", "later")])
def test_wrong_typed_header_is_rejected(tmp_path, field, value):
    d = _saved(tmp_path)
    h = json.loads((d / "episode.json").read_text())
    h[field] = value
    (d / "episode.json").write_text(json.dumps(h))
    with pytest.raises(ValueError):
        load_episode(d)


@pytest.mark.parametrize("field,value", [("kind", "skilll"), ("index", "0"), ("t", "0"),
                                         ("obs_before", None), ("hash", 3)])
def test_wrong_typed_step_is_rejected(tmp_path, field, value):
    d = _saved(tmp_path)
    s = json.loads((d / "steps.jsonl").read_text())
    s[field] = value
    (d / "steps.jsonl").write_text(json.dumps(s) + "\n")
    with pytest.raises(ValueError):
        load_episode(d)
