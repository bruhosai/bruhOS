import pytest

from bruhos.schemas import Episode, Step
from bruhos.trace.writer import TraceWriter, load_episode


def _sample_episode(episode_id: str = "ep_001", started_at: float = 1.0) -> Episode:
    step = Step(
        index=0,
        t=1.25,
        call={"skill": "stand", "args": {}},
        outcome={"status": "ok"},
        obs_before={"t": 1.0, "frame": 0},
        obs_after={"t": 1.25, "frame": 1},
        kind="skill",
        hash="a" * 64,
    )
    return Episode(
        episode_id=episode_id,
        instruction="Stand up.",
        brain="rules",
        body="sim",
        started_at=started_at,
        steps=[step],
        success=True,
        ended_at=1.5,
        end_reason="completed",
    )


@pytest.mark.parametrize("bad_id", ["", " ", ".", "..", "../escape", "sub/dir", "sub\\dir", "/tmp/abs", "ep\x00id", " pad "])
def test_trace_writer_rejects_unsafe_episode_ids(tmp_path, bad_id):
    writer = TraceWriter(tmp_path / "traces")
    ep = _sample_episode(episode_id=bad_id)
    with pytest.raises(ValueError):
        writer.write(ep)


def test_trace_writer_rejects_non_finite_floats_before_partial_write(tmp_path):
    writer = TraceWriter(tmp_path / "traces")
    ep = _sample_episode(episode_id="ep_nan", started_at=float("nan"))
    with pytest.raises(ValueError):
        writer.write(ep)
    assert not (tmp_path / "traces" / "ep_nan" / "episode.json").exists()


def test_load_episode_ignores_blank_lines_and_roundtrips_utf8(tmp_path):
    writer = TraceWriter(tmp_path / "traces")
    ep = _sample_episode(episode_id="ep_utf8")
    ep.instruction = "Pick up café cup — north."
    d = writer.write(ep)
    with (d / "steps.jsonl").open("a", encoding="utf-8") as f:
        f.write("\n")
    loaded = load_episode(d)
    assert loaded.episode_id == "ep_utf8"
    assert loaded.instruction == "Pick up café cup — north."
    assert len(loaded.steps) == 1
