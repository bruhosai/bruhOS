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


_STEP_KINDS = {"skill", "recovery", "rejected", "stop"}


def _is_number(v: object) -> bool:
    return type(v) in (int, float) and math.isfinite(v)


def _validate_restored(h: dict, steps: list[Step]) -> None:
    """Reject a saved trace whose fields have the wrong types.

    JSON happily round-trips ``"false"`` for ``success`` (truthy downstream, so a
    failed episode reads as completed) or an unknown step ``kind`` (silently
    dropped from LeRobot export). A malformed backup must fail at load, not
    restore into a state with different meaning.
    """
    for k in ("episode_id", "instruction", "brain", "body", "end_reason",
              "skillpack_hash", "brain_version", "trace_root"):
        if not isinstance(h[k], str):
            raise ValueError(f"episode.json: {k} must be a string, got {h[k]!r}")
    if not _is_number(h["started_at"]):
        raise ValueError(f"episode.json: started_at must be a finite number, got {h['started_at']!r}")
    if h["ended_at"] is not None and not _is_number(h["ended_at"]):
        raise ValueError(f"episode.json: ended_at must be a finite number or null, got {h['ended_at']!r}")
    if not isinstance(h["plan"], list):
        raise ValueError(f"episode.json: plan must be a list, got {h['plan']!r}")
    if not isinstance(h["success"], bool):
        raise ValueError(f"episode.json: success must be a boolean, got {h['success']!r}")
    for k in ("falls", "recoveries"):
        if type(h[k]) is not int or h[k] < 0:
            raise ValueError(f"episode.json: {k} must be a non-negative integer, got {h[k]!r}")
    for s in steps:
        if type(s.index) is not int or not _is_number(s.t):
            raise ValueError(f"steps.jsonl: step index/t must be numeric, got index={s.index!r} t={s.t!r}")
        if s.kind not in _STEP_KINDS:
            raise ValueError(f"steps.jsonl: unknown step kind {s.kind!r}")
        if not all(isinstance(v, dict) for v in (s.call, s.outcome, s.obs_before)):
            raise ValueError("steps.jsonl: call/outcome/obs_before must be objects")
        if s.obs_after is not None and not isinstance(s.obs_after, dict):
            raise ValueError("steps.jsonl: obs_after must be an object or null")
        if not isinstance(s.hash, str):
            raise ValueError(f"steps.jsonl: hash must be a string, got {s.hash!r}")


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
    _validate_restored(h, steps)
    return Episode(
        episode_id=h["episode_id"], instruction=h["instruction"], brain=h["brain"], body=h["body"],
        started_at=h["started_at"], plan=h["plan"], steps=steps, success=h["success"],
        recoveries=h["recoveries"], falls=h["falls"], ended_at=h["ended_at"], end_reason=h["end_reason"],
        skillpack_hash=h["skillpack_hash"], brain_version=h["brain_version"], trace_root=h["trace_root"],
    )
