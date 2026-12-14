"""Local trace layout: ``<root>/<episode_id>/episode.json`` + ``steps.jsonl``."""

from __future__ import annotations

import json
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
    with (d / "steps.jsonl").open() as f:
        for line in f:
            s = json.loads(line)
            steps.append(Step(index=s["index"], t=s["t"], call=s["call"], outcome=s["outcome"],
                              obs_before=s["obs_before"], obs_after=s.get("obs_after"),
                              kind=s.get("kind", "skill"), hash=s.get("hash", "")))
    # Optional fields fall back to the Episode defaults so traces written before
    # a field existed still load (unverified) instead of vanishing from history.
    return Episode(
        episode_id=h["episode_id"], instruction=h["instruction"], brain=h["brain"], body=h["body"],
        started_at=h["started_at"], plan=h.get("plan", []), steps=steps, success=h.get("success", False),
        recoveries=h.get("recoveries", 0), falls=h.get("falls", 0), ended_at=h.get("ended_at"),
        end_reason=h.get("end_reason", ""), skillpack_hash=h.get("skillpack_hash", ""),
        brain_version=h.get("brain_version", ""), trace_root=h.get("trace_root", ""),
    )
