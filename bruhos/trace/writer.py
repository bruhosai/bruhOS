"""Local trace layout: ``<root>/<episode_id>/episode.json`` + ``steps.jsonl``."""

from __future__ import annotations

import json
from pathlib import Path

from bruhos.schemas import Episode, Step


class TraceWriter:
    def __init__(self, root: str | Path = "traces"):
        self.root = Path(root)

    def write(self, ep: Episode) -> Path:
        # episode_id is data (it round-trips through episode.json), not a path: it must
        # stay a single component under root, and no pre-planted symlink may redirect
        # the trace files elsewhere. The dashboard already refuses linked traces on read.
        eid = ep.episode_id
        if not isinstance(eid, str) or eid in ("", ".", "..") or any(c in eid for c in "/\\:\0"):
            raise ValueError(f"episode_id is not a single path component: {eid!r}")
        d = self.root / eid
        if d.is_symlink():
            raise ValueError(f"refusing to write a trace through a symlink: {d}")
        d.mkdir(parents=True, exist_ok=True)
        for name in ("steps.jsonl", "episode.json"):
            if (d / name).is_symlink():
                raise ValueError(f"refusing to write a trace through a symlink: {d / name}")
        with (d / "steps.jsonl").open("w") as f:
            for s in ep.steps:
                f.write(json.dumps(s.to_dict(), sort_keys=True) + "\n")
        (d / "episode.json").write_text(json.dumps(ep.header(), indent=2, sort_keys=True) + "\n")
        return d


def load_episode(path: str | Path) -> Episode:
    d = Path(path)
    h = json.loads((d / "episode.json").read_text())
    steps = []
    with (d / "steps.jsonl").open() as f:
        for line in f:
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
