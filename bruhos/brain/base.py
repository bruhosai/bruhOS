"""Planner interface and the shared plan parser / integration guard."""

from __future__ import annotations

import json
import numbers
import re
from abc import ABC, abstractmethod
from collections.abc import Iterable
from typing import Any

from bruhos.schemas import Observation, SkillCall, parse_call
from bruhos.skills.registry import positional_args


class IntegrationError(RuntimeError):
    """A brain produced something that must never reach the body (e.g. raw joint actions)."""


class Planner(ABC):
    name = "planner"
    version = "0"

    @abstractmethod
    def plan(self, instruction: str, obs: Observation, catalog: list[dict[str, Any]]) -> list[SkillCall]:
        ...

    def replan(self, instruction: str, obs: Observation, catalog: list[dict[str, Any]],
               history: list[dict[str, Any]]) -> list[SkillCall]:
        """Called after a failed skill. Default: plan again from the current observation."""
        return self.plan(instruction, obs, catalog)


def _is_number_chunk(x: Any) -> bool:
    if isinstance(x, numbers.Number) and not isinstance(x, bool):
        return True
    return isinstance(x, (list, tuple)) and len(x) > 0 and all(_is_number_chunk(v) for v in x)


def guard_no_joint_actions(raw: Any) -> None:
    """Reject continuous action chunks (e.g. GR00T / VLA joint targets). Skills only."""
    items = raw.get("plan", raw.get("actions", raw)) if isinstance(raw, dict) else raw
    if _is_number_chunk(items) or (isinstance(items, list) and any(_is_number_chunk(i) for i in items)):
        raise IntegrationError("brain returned a continuous action chunk; bruhOS only executes whitelisted skills")


_FENCE = re.compile(r"^```(?:json)?\s*|\s*```$", re.MULTILINE)


def parse_plan(raw: Any) -> list[SkillCall]:
    """Accept ``{"plan": [...]}``, a list of ``{"skill", "args"}`` objects, or shorthand strings.

    The container may be any iterable of those items (a reasoner wrapper streaming
    sub-steps from a generator included), and an item may already be a ``SkillCall``
    — the type ``Planner.plan`` returns — instead of being rejected for not being a
    dict. A bare string/dict plan value is still an error, never iterated by
    character/key.
    """
    if isinstance(raw, (bytes, str)):
        text = _FENCE.sub("", raw.decode() if isinstance(raw, bytes) else raw).strip()
        raw = json.loads(text)
    guard_no_joint_actions(raw)
    items = raw.get("plan") if isinstance(raw, dict) else raw
    if isinstance(items, (str, bytes, dict)) or not isinstance(items, Iterable):
        raise ValueError(f"plan must be a list, got {type(items).__name__}")
    items = list(items)
    # Materializing an iterable can reveal a joint-action chunk the first guard
    # could not see inside a generator; run it again on the concrete items.
    guard_no_joint_actions(items)
    pos = positional_args()
    calls = []
    for i in items:
        if isinstance(i, str):
            calls.append(parse_call(i, pos))
        elif isinstance(i, SkillCall):
            # The already-parsed path gets the same validation as from_dict:
            # a malformed SkillCall must not slip past the boundary that
            # rejects the equivalent dict.
            if not isinstance(i.skill, str) or not isinstance(i.args, dict):
                raise ValueError(f"not a skill call: {i!r}")
            calls.append(SkillCall(i.skill, dict(i.args)))
        else:
            calls.append(SkillCall.from_dict(i))
    return calls
