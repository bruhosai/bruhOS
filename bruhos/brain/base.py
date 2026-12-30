"""Planner interface and the shared plan parser / integration guard."""

from __future__ import annotations

import json
import numbers
import re
from abc import ABC, abstractmethod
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


_FENCE_OPEN = re.compile(r"\A\s*```[a-zA-Z0-9]*[ \t]*(?:\r\n|\r|\n)?")
_FENCED_WHOLE = re.compile(r"\A\s*```[a-zA-Z0-9]*[ \t]*(?:\r\n|\r|\n)?(.*)```\s*\Z", re.DOTALL)
_FENCED_ANY = re.compile(r"```[a-zA-Z0-9]*[ \t]*(?:\r\n|\r|\n)?(.*?)```", re.DOTALL)


def _json_candidates(text: str) -> list[str]:
    """Texts worth trying as the plan JSON, best first.

    Matched-fence extraction replaces the old MULTILINE strip, which had
    no boundary after the language tag (```jsonl / ```jsonc kept their
    last letter and broke the parse), rewrote fence-like interior lines,
    and failed on a preamble before the fence. Candidates: the whole
    text as one fenced block (greedy, so ``` lines inside string values
    survive), a fenced block after a preamble, an unclosed fence with
    its opening line stripped, and the bare text. The line break after
    the opening fence is optional and may be LF, CRLF, or CR, so a
    payload that starts on the fence line itself still extracts.
    """
    out: list[str] = []

    def add(s: str) -> None:
        s = s.strip()
        if s and s not in out:
            out.append(s)

    m = _FENCED_WHOLE.match(text)
    if m:
        add(m.group(1))
    m = _FENCED_ANY.search(text)
    if m:
        add(m.group(1))
    add(_FENCE_OPEN.sub("", text.strip()))
    add(text)
    return out


def parse_plan(raw: Any) -> list[SkillCall]:
    """Accept ``{"plan": [...]}``, a list of ``{"skill", "args"}`` objects, or shorthand strings."""
    if isinstance(raw, (bytes, str)):
        text = raw.decode() if isinstance(raw, bytes) else raw
        parsed: Any = None
        err: json.JSONDecodeError | None = None
        for cand in _json_candidates(text):
            try:
                parsed = json.loads(cand)
                break
            except json.JSONDecodeError as e:
                if err is None:
                    err = e
        if parsed is None and err is not None:
            raise err
        raw = parsed
    guard_no_joint_actions(raw)
    items = raw.get("plan") if isinstance(raw, dict) else raw
    if not isinstance(items, list):
        raise ValueError(f"plan must be a list, got {type(items).__name__}")
    pos = positional_args()
    return [parse_call(i, pos) if isinstance(i, str) else SkillCall.from_dict(i) for i in items]
