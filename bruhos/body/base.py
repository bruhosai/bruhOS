"""Body interface. Skills are written once against these primitives and run on sim or hardware."""

from __future__ import annotations

from abc import ABC, abstractmethod

from bruhos.schemas import Detection, Observation

PRIMITIVES = (
    "stand",
    "forward",
    "turn_left",
    "turn_right",
    "grab",
    "release",
    "kick_left",
    "kick_right",
    "wave",
    "stand_up_front",
    "stand_up_back",
)


class Body(ABC):
    name: str = "body"
    turn_step_deg: float = 15.0

    @abstractmethod
    def observe(self) -> Observation:
        """Compressed observation of the current state. Never raw video."""

    @abstractmethod
    def act(self, primitive: str) -> bool:
        """Run one primitive to completion. Returns False if the body could not run it."""

    @abstractmethod
    def halt(self) -> None:
        """Stop motion immediately. Must be safe to call from any thread."""

    def close(self) -> None:
        pass


def grabbed_name(detections: list[Detection]) -> str:
    """Name the object a successful grab most likely took: the nearest grabbable
    detection from the last observation (the sim excludes box/ball from grabs the
    same way). Falls back to "object" when nothing grabbable was seen, so the
    holding state is never silently invented."""
    grabbable = [d for d in detections if d.label not in {"box", "ball"}]
    if not grabbable:
        return "object"
    nearest = min(grabbable, key=lambda d: (d.distance_m if d.distance_m is not None else 1e9,
                                            abs(d.bearing_deg)))
    return nearest.name
