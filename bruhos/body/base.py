"""Body interface. Skills are written once against these primitives and run on sim or hardware."""

from __future__ import annotations

from abc import ABC, abstractmethod

from bruhos.schemas import Observation


def body_config_text(section: dict, key: str, default: str | None = None) -> str | None:
    """A ``[body]`` text setting (name, url, sdk_path, action_path) from operator config.

    Wrong-typed values used to fail far from the typo, or not at all: a non-string
    ``name`` was sealed into every trace header (and the dashboard then skipped the
    episode as wrong-typed), a non-string ``sdk_path`` was inserted into ``sys.path``
    and silently ignored by the import system, a non-string ``action_path`` made the
    SDK raise ``TypeError`` so ``act()`` retried without the configured directory,
    and a non-string/blank bridge ``url`` blew up inside ``urlsplit``/websockets.
    Reject at load, before any SDK load or socket connect. ``None`` (absent) is
    allowed only when there is no default, for optional paths.
    """
    value = section.get(key, default)
    if value is None and default is None:
        return None
    if not isinstance(value, str) or not value.strip() or value != value.strip():
        raise ValueError(f"[body] {key} must be a non-blank string, got {value!r}")
    return value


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
