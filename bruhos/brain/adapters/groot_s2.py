"""Isaac GR00T System-2 adapter \u2014 stub in v0.1.

Contract: GR00T's reasoning head decomposes a task into sub-steps, which map onto bruhOS skills:

    GR00T_S2(image, "Put the red one in the box.")
      -> ["detect", "walk_toward(red_block)", "grab", "walk_toward(box)", "release"]

The DiT action head (continuous whole-body joint chunks) is never routed to the TonyPi servos;
``parse_plan`` raises ``IntegrationError`` if such output shows up.

v0.1 ships the contract and the guard. Pass ``reasoner`` (any callable returning sub-step strings,
e.g. a wrapper around a GR00T inference server) to use it; the real wrapper lands in v0.2.

Like every other network-backed adapter (OpenAI/Qwen/LFM3/LeRobot all take ``timeout``), planning
is time-bounded: ``timeout`` (seconds, default 60) caps the frame provider plus reasoner call, so
a hung inference server cannot block the episode forever. The call runs on a daemon thread; on
timeout ``TimeoutError`` is raised and the late result, if it ever arrives, is discarded. Pass
``timeout=None`` to wait indefinitely (the pre-existing behaviour).
"""

from __future__ import annotations

import math
import threading
from typing import Any, Callable

from bruhos.brain.base import Planner, parse_plan
from bruhos.schemas import Observation, SkillCall

Reasoner = Callable[[bytes | None, str, dict[str, Any]], Any]


class GR00TS2Planner(Planner):
    name = "groot_s2"
    version = "groot_s2-stub-0.1"

    def __init__(self, reasoner: Reasoner | None = None, frame_provider: Callable[[], bytes | None] | None = None,
                 timeout: float | None = 60.0):
        if timeout is not None and (isinstance(timeout, bool) or not isinstance(timeout, (int, float))
                                    or not math.isfinite(timeout) or timeout <= 0):
            raise ValueError(f"timeout must be a positive number of seconds or None, got {timeout!r}")
        self.reasoner = reasoner
        self.frame_provider = frame_provider
        self.timeout = timeout

    def _ask(self, instruction: str, obs: Observation) -> Any:
        frame = self.frame_provider() if self.frame_provider is not None else None
        assert self.reasoner is not None
        return self.reasoner(frame, instruction, obs.to_dict())

    def plan(self, instruction: str, obs: Observation, catalog: list[dict[str, Any]]) -> list[SkillCall]:
        if self.reasoner is None:
            raise NotImplementedError("GR00T S2 adapter is a stub in v0.1: pass reasoner=... (see module docstring)")
        if self.timeout is None:
            return parse_plan(self._ask(instruction, obs))
        result: dict[str, Any] = {}

        def run() -> None:
            try:
                result["raw"] = self._ask(instruction, obs)
            except BaseException as e:  # propagate the reasoner's own error unchanged
                result["error"] = (e, e.__traceback__)

        worker = threading.Thread(target=run, name="groot-s2-reasoner", daemon=True)
        worker.start()
        worker.join(self.timeout)
        if worker.is_alive():
            raise TimeoutError(f"GR00T S2 reasoner did not return within {self.timeout:g}s")
        if "error" in result:
            error, tb = result["error"]
            raise error.with_traceback(tb)
        return parse_plan(result["raw"])
