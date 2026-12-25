"""Local trace layout: ``<root>/<episode_id>/episode.json`` + ``steps.jsonl``."""

from __future__ import annotations

import json
from pathlib import Path

from bruhos.schemas import Episode, Step


def _validate_episode_id(episode_id: str, root: Path) -> Path:
    if not isinstance(episode_id, str) or not episode_id or episode_id.strip() != episode_id:
        raise ValueError(f"invalid episode_id {episode_id!r}")
    if episode_id in {".", ".."} or "/" in episode_id or "\\" in episode_id or "\x00" in episode_id:
        raise ValueError(f"unsafe episode_id {episode_id!r}")
    root_resolved = root.resolve()
    target = (root_resolved / episode_id).resolve()
    if target.parent != root_resolved:
        raise ValueError(f"episode_id escapes trace root: {episode_id!r}")
    return root / episode_id


class TraceWriter:
    def __init__(self, root: str | Path = "traces"):
        self.root = Path(root)

    def write(self, ep: Episode) -> Path:
        d = _validate_episode_id(ep.episode_id, self.root)
        d.mkdir(parents=True, exist_ok=True)
        step_lines = [json.dumps(s.to_dict(), sort_keys=True, allow_nan=False) + "\n" for s in ep.steps]
        header_text = json.dumps(ep.header(), indent=2, sort_keys=True, allow_nan=False) + "\n"
        with (d / "steps.jsonl").open("w", encoding="utf-8") as f:
            f.writelines(step_lines)
        (d / "episode.json").write_text(header_text, encoding="utf-8")
        return d


def load_episode(path: str | Path) -> Episode:
    d = Path(path)
    h = json.loads((d / "episode.json").read_text(encoding="utf-8"))
    steps = []
    with (d / "steps.jsonl").open(encoding="utf-8") as f:
        for line in f:
            if not line.strip():
                continue
            s = json.loads(line)
            steps.append(Step(index=s["index"], t=s["t"], call=s["call"], outcome=s["outcome"],
                              obs_before=s["obs_before"], obs_after=s["obs_after"],
                              kind=s["kind"], hash=s["hash"]))
    return Episode(
        episode_id=h["episode_id"], instruction=h["instruction"], brain=h["brain"], body=h["body"],
        started_at=h["started_at"], plan=h["plan"], steps=steps, success=h["success"],
        recoveries=h["recoveries"], falls=h["falls"], ended_at=h["ended_at"], end_reason=h["end_reason"],
        skillpack_hash=h["skillpack_hash"], brain_version=h["brain_version"], trace_root=h["trace_root"],
    )
