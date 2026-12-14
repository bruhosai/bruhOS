"""Local trace layout: ``<root>/<episode_id>/episode.json`` + ``steps.jsonl``."""

from __future__ import annotations

import json
import math
from pathlib import Path

from bruhos.schemas import Episode, Step


class TraceWriter:
    def __init__(self, root: str | Path = "traces"):
        self.root = Path(root)

    def write(self, ep: Episode) -> Path:
        d = self.root / ep.episode_id
        d.mkdir(parents=True, exist_ok=True)
        with (d / "steps.jsonl").open("w") as f:
            for s in ep.steps:
                f.write(json.dumps(s.to_dict(), sort_keys=True) + "\n")
        (d / "episode.json").write_text(json.dumps(ep.header(), indent=2, sort_keys=True) + "\n")
        return d


def load_episode(path: str | Path) -> Episode:
    d = Path(path)
    h = json.loads((d / "episode.json").read_text())
    steps = []
    prev_t = None
    with (d / "steps.jsonl").open() as f:
        for expected, line in enumerate(f):
            s = json.loads(line)
            # Replay (verify / LeRobot export) assumes file order is execution
            # order: index must be sequential and t non-decreasing (equal t is
            # legitimate, e.g. a rejected plan before any actuation). A sealed
            # but out-of-order trace otherwise verifies and exports negative,
            # decreasing LeRobot timestamps.
            if type(s["index"]) is not int or s["index"] != expected:
                raise ValueError(
                    f"steps.jsonl out of order: expected index {expected}, got {s['index']!r}")
            t = s["t"]
            if type(t) not in (int, float) or not math.isfinite(t) or (prev_t is not None and t < prev_t):
                raise ValueError(f"steps.jsonl timestamps not monotonic at index {expected}: {t!r}")
            prev_t = t
            steps.append(Step(index=s["index"], t=t, call=s["call"], outcome=s["outcome"],
                              obs_before=s["obs_before"], obs_after=s["obs_after"],
                              kind=s["kind"], hash=s["hash"]))
    return Episode(
        episode_id=h["episode_id"], instruction=h["instruction"], brain=h["brain"], body=h["body"],
        started_at=h["started_at"], plan=h["plan"], steps=steps, success=h["success"],
        recoveries=h["recoveries"], falls=h["falls"], ended_at=h["ended_at"], end_reason=h["end_reason"],
        skillpack_hash=h["skillpack_hash"], brain_version=h["brain_version"], trace_root=h["trace_root"],
    )
