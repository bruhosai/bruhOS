"""Isaac GR00T System-2 adapter — stub in v0.1.

Contract: GR00T's reasoning head decomposes a task into sub-steps, which map onto bruhOS skills:

    GR00T_S2(image, "Put the red one in the box.")
      -> ["detect", "walk_toward(red_block)", "grab", "walk_toward(box)", "release"]

The DiT action head (continuous whole-body joint chunks) is never routed to the TonyPi servos;
``parse_plan`` raises ``IntegrationError`` if such output shows up.

v0.1 ships the contract and the guard. Pass ``reasoner`` (any callable returning sub-step strings,
e.g. a wrapper around a GR00T inference server) to use it; the real wrapper lands in v0.2. The
reasoner is called as ``reasoner(frame, instruction, obs_dict)``; a reasoner that accepts a fourth
positional argument (or a keyword-only ``catalog``) also receives the skill catalog the runtime
handed to ``plan()``, so a wrapper can restrict itself to the skills that actually exist instead
of hard-coding the built-in names.
"""

from __future__ import annotations

import inspect
from typing import Any, Callable

from bruhos.brain.base import Planner, parse_plan
from bruhos.schemas import Observation, SkillCall

# (frame, instruction, obs_dict) or (frame, instruction, obs_dict, catalog)
Reasoner = Callable[..., Any]


def _call_reasoner(reasoner: Reasoner, frame: bytes | None, instruction: str,
                   obs: dict[str, Any], catalog: list[dict[str, Any]]) -> Any:
    """Forward the catalog only to reasoners that declare they want it.

    Existing three-argument reasoners keep working unchanged; a reasoner with a
    fourth positional parameter (or a keyword-only ``catalog``) gets the same
    catalog every other planner receives in ``plan()``.
    """
    try:
        params = list(inspect.signature(reasoner).parameters.values())
    except (TypeError, ValueError):
        return reasoner(frame, instruction, obs)
    positional = [p for p in params
                  if p.kind in (inspect.Parameter.POSITIONAL_ONLY,
                                inspect.Parameter.POSITIONAL_OR_KEYWORD)]
    if len(positional) >= 4:
        return reasoner(frame, instruction, obs, catalog)
    if any(p.kind is inspect.Parameter.KEYWORD_ONLY and p.name == "catalog" for p in params):
        return reasoner(frame, instruction, obs, catalog=catalog)
    return reasoner(frame, instruction, obs)


class GR00TS2Planner(Planner):
    name = "groot_s2"
    version = "groot_s2-stub-0.1"

    def __init__(self, reasoner: Reasoner | None = None, frame_provider: Callable[[], bytes | None] | None = None):
        self.reasoner = reasoner
        self.frame_provider = frame_provider

    def plan(self, instruction: str, obs: Observation, catalog: list[dict[str, Any]]) -> list[SkillCall]:
        if self.reasoner is None:
            raise NotImplementedError("GR00T S2 adapter is a stub in v0.1: pass reasoner=... (see module docstring)")
        frame = self.frame_provider() if self.frame_provider else None
        return parse_plan(_call_reasoner(self.reasoner, frame, instruction, obs.to_dict(), catalog))
