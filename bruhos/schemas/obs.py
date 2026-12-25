"""Compressed observation: what the Brain sees instead of raw video."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import asdict, dataclass, field
import math
from typing import Any


def _find_sort_key(d: "Detection") -> tuple[int, float, float]:
    dist = d.distance_m
    if (
        isinstance(dist, (int, float))
        and not isinstance(dist, bool)
        and math.isfinite(dist)
        and dist >= 0.0
    ):
        dist_rank = (0, float(dist))
    else:
        dist_rank = (1, math.inf)
    bearing = d.bearing_deg
    if isinstance(bearing, (int, float)) and not isinstance(bearing, bool) and math.isfinite(bearing):
        bearing_key = abs(float(bearing))
    else:
        bearing_key = math.inf
    return (dist_rank[0], dist_rank[1], bearing_key)


@dataclass
class Detection:
    label: str                      # "block", "box", "ball", "face", ...
    color: str | None = None        # "red", "blue", ...
    bearing_deg: float = 0.0        # + left, - right, relative to heading
    distance_m: float | None = None
    confidence: float = 1.0

    @property
    def name(self) -> str:
        return f"{self.color}_{self.label}" if self.color else self.label

    def matches(self, target: str) -> bool:
        """`red_block`, `red`, `block`, `box` all resolve against label/color."""
        if not isinstance(target, str):
            return False
        tokens = {t for t in target.lower().replace("-", "_").split("_") if t and t not in {"the", "one"}}
        have = {self.label.lower()} | ({self.color.lower()} if self.color else set())
        return bool(tokens) and tokens <= have


@dataclass
class Imu:
    roll_deg: float = 0.0
    pitch_deg: float = 0.0
    fallen: bool = False
    fell_forward: bool | None = None   # None when upright


@dataclass
class LineReading:
    visible: bool = False
    offset: float = 0.0                # -1 (far left) .. +1 (far right)


@dataclass
class Observation:
    t: float
    frame: int
    objects: list[Detection] = field(default_factory=list)
    imu: Imu = field(default_factory=Imu)
    line: LineReading = field(default_factory=LineReading)
    holding: str | None = None

    def find(self, target: str) -> Detection | None:
        hits = [d for d in self.objects if d.matches(target)]
        if not hits:
            return None
        return min(hits, key=_find_sort_key)

    def to_dict(self) -> dict[str, Any]:
        d = asdict(self)
        for o in d["objects"]:
            o["name"] = f"{o['color']}_{o['label']}" if o["color"] else o["label"]
        return d

    @classmethod
    def from_dict(cls, d: dict[str, Any]) -> "Observation":
        if not isinstance(d, Mapping):
            raise TypeError("Observation payload must be a mapping")
        raw_objects = d.get("objects")
        if raw_objects is None:
            raw_objects = []
        elif not isinstance(raw_objects, list):
            raise TypeError("Observation 'objects' must be a list")
        raw_imu = d.get("imu")
        if raw_imu is None:
            raw_imu = {}
        elif not isinstance(raw_imu, Mapping):
            raise TypeError("Observation 'imu' must be a mapping")
        raw_line = d.get("line")
        if raw_line is None:
            raw_line = {}
        elif not isinstance(raw_line, Mapping):
            raise TypeError("Observation 'line' must be a mapping")
        objects = []
        for o in raw_objects:
            if not isinstance(o, Mapping):
                raise TypeError("Detection entry must be a mapping")
            objects.append(Detection(**{k: v for k, v in o.items() if k != "name"}))
        return cls(
            t=d["t"], frame=d["frame"],
            objects=objects,
            imu=Imu(**raw_imu),
            line=LineReading(**raw_line),
            holding=d.get("holding"),
        )
