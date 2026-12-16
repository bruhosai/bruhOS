"""Isaac GR00T System-2 adapter — stub in v0.1.

Contract: GR00T's reasoning head decomposes a task into sub-steps, which map onto bruhOS skills:

    GR00T_S2(image, "Put the red one in the box.")
      -> ["detect", "walk_toward(red_block)", "grab", "walk_toward(box)", "release"]

The DiT action head (continuous whole-body joint chunks) is never routed to the TonyPi servos;
``parse_plan`` raises ``IntegrationError`` if such output shows up.

v0.1 ships the contract and the guard. Pass ``reasoner`` (any callable returning sub-step strings,
e.g. a wrapper around a GR00T inference server) to use it; the real wrapper lands in v0.2.
"""

from __future__ import annotations

import logging
from typing import Any, Callable

from bruhos.brain.base import Planner, parse_plan
from bruhos.schemas import Observation, SkillCall

Reasoner = Callable[[bytes | None, str, dict[str, Any]], Any]

log = logging.getLogger(__name__)


class GR00TS2Planner(Planner):
    name = "groot_s2"
    version = "groot_s2-stub-0.1"

    def __init__(self, reasoner: Reasoner | None = None, frame_provider: Callable[[], bytes | None] | None = None):
        self.reasoner = reasoner
        self.frame_provider = frame_provider

    def plan(self, instruction: str, obs: Observation, catalog: list[dict[str, Any]]) -> list[SkillCall]:
        if self.reasoner is None:
            raise NotImplementedError("GR00T S2 adapter is a stub in v0.1: pass reasoner=... (see module docstring)")
        return parse_plan(self.reasoner(self._frame(), instruction, obs.to_dict()))

    def _frame(self) -> bytes | None:
        """The camera frame for the reasoner, or None when there is no usable frame.

        ``frame=None`` is already a supported input (no provider configured), so a
        provider that raises (camera glitch, encode failure) or returns a non-bytes
        value degrades to observation-only reasoning instead of failing the whole
        episode as a brain error before the reasoner ever runs.
        """
        if not self.frame_provider:
            return None
        try:
            frame = self.frame_provider()
        except Exception as e:
            log.warning("frame provider failed (%s); reasoning from observation only", e)
            return None
        if frame is None or isinstance(frame, bytes):
            return frame
        if isinstance(frame, bytearray):
            return bytes(frame)
        log.warning("frame provider returned %s, not bytes; reasoning from observation only",
                    type(frame).__name__)
        return None
