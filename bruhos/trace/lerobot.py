"""LeRobot-aligned frame export.

v0.1 aligns field names and shapes with the LeRobot dataset convention
(``observation.state``, ``action``, ``timestamp``, ``frame_index``, ``episode_index``,
``index``, ``task``, ``next.done``, ``next.success``). Writing an actual ``LeRobotDataset``
(parquet + meta + videos) is v0.2 and will live behind the optional ``lerobot`` dependency.
"""

from __future__ import annotations

from collections.abc import Mapping
import ctypes
import math
from typing import Any

from bruhos.schemas import Episode
from bruhos.skills import SKILLS

SKILL_INDEX = {name: i for i, name in enumerate(sorted(SKILLS))}

STATE_NAMES = ["imu.roll_deg", "imu.pitch_deg", "imu.fallen", "holding", "n_objects", "line.visible", "line.offset"]
ACTION_NAMES = ["skill_id", "status_ok"]

LEROBOT_FEATURES: dict[str, dict[str, Any]] = {
    "observation.state": {"dtype": "float32", "shape": [len(STATE_NAMES)], "names": STATE_NAMES},
    "action": {"dtype": "float32", "shape": [len(ACTION_NAMES)], "names": ACTION_NAMES},
    "timestamp": {"dtype": "float32", "shape": [1], "names": None},
    "frame_index": {"dtype": "int64", "shape": [1], "names": None},
    "episode_index": {"dtype": "int64", "shape": [1], "names": None},
    "index": {"dtype": "int64", "shape": [1], "names": None},
    "next.done": {"dtype": "bool", "shape": [1], "names": None},
    "next.success": {"dtype": "bool", "shape": [1], "names": None},
}


def _finite_float(val: Any, name: str, *, float32: bool = False) -> float:
    if isinstance(val, bool) or not isinstance(val, (int, float)):
        raise ValueError(f"{name} must be a finite number, got {val!r}")
    out = float(val)
    if not math.isfinite(out):
        raise ValueError(f"{name} must be finite, got {val!r}")
    if float32 and not math.isfinite(ctypes.c_float(out).value):
        raise ValueError(f"{name} overflows float32 range, got {val!r}")
    return out


def _nonneg_int(val: Any, name: str) -> int:
    if isinstance(val, bool) or not isinstance(val, int) or val < 0:
        raise ValueError(f"{name} must be a non-negative integer, got {val!r}")
    return val


def _state(obs: dict[str, Any]) -> list[float]:
    if not isinstance(obs, Mapping):
        raise TypeError("obs_before must be a mapping")
    imu = obs.get("imu") or {}
    line = obs.get("line") or {}
    objects = obs.get("objects")
    if not isinstance(imu, Mapping) or not isinstance(line, Mapping):
        raise TypeError("imu and line sections must be mappings")
    if objects is None:
        objects = []
    elif not isinstance(objects, list):
        raise TypeError("objects section must be a list")
    return [
        _finite_float(imu.get("roll_deg", 0.0), "imu.roll_deg", float32=True),
        _finite_float(imu.get("pitch_deg", 0.0), "imu.pitch_deg", float32=True),
        float(bool(imu.get("fallen"))),
        float(obs.get("holding") is not None),
        _finite_float(len(objects), "n_objects", float32=True),
        float(bool(line.get("visible"))),
        _finite_float(line.get("offset", 0.0), "line.offset", float32=True),
    ]


def to_lerobot_frames(ep: Episode, episode_index: int = 0, start_index: int = 0) -> list[dict[str, Any]]:
    _nonneg_int(episode_index, "episode_index")
    _nonneg_int(start_index, "start_index")
    steps = [s for s in ep.steps if s.kind in {"skill", "recovery", "stop"}]
    t0 = _finite_float(steps[0].t, "step.t") if steps else 0.0
    frames = []
    for i, s in enumerate(steps):
        last = i == len(steps) - 1
        step_t = _finite_float(s.t, "step.t")
        rel_t = _finite_float(round(step_t - t0, 4), "timestamp", float32=True)
        frames.append({
            "observation.state": _state(s.obs_before),
            "action": [float(SKILL_INDEX.get(s.call["skill"], -1)), float(s.outcome["status"] == "ok")],
            "timestamp": rel_t,
            "frame_index": i,
            "episode_index": episode_index,
            "index": start_index + i,
            "task": ep.instruction,
            "next.done": last,
            "next.success": bool(last and ep.success),
            "bruhos.call": s.call,
            "bruhos.step_hash": s.hash,
        })
    return frames
