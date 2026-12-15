"""Skill call and outcome. The Brain emits SkillCalls; the Runtime returns Outcomes."""

from __future__ import annotations

import json
import re
from dataclasses import asdict, dataclass, field
from enum import Enum
from typing import Any


class Status(str, Enum):
    OK = "ok"
    FAILED = "failed"
    FALLEN = "fallen"
    STOPPED = "stopped"
    REJECTED = "rejected"


@dataclass
class SkillCall:
    skill: str
    args: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, d: dict[str, Any]) -> "SkillCall":
        if not isinstance(d, dict) or not isinstance(d.get("skill"), str):
            raise ValueError(f"not a skill call: {d!r}")
        args = d.get("args") or {}
        if not isinstance(args, dict):
            raise ValueError(f"args must be an object: {d!r}")
        return cls(skill=d["skill"], args=args)

    def __str__(self) -> str:
        inner = ", ".join(f"{k}={_format_value(v)}" for k, v in self.args.items())
        return f"{self.skill}({inner})"


@dataclass
class Outcome:
    status: Status
    detail: str = ""
    data: dict[str, Any] = field(default_factory=dict)

    @property
    def ok(self) -> bool:
        return self.status is Status.OK

    def to_dict(self) -> dict[str, Any]:
        return {"status": self.status.value, "detail": self.detail, "data": self.data}


_BARE = re.compile(r"^[A-Za-z_][A-Za-z0-9_.-]*$")


def _format_value(v: Any) -> str:
    """Bare for plain names (``target=red_block``); JSON-quoted otherwise, so a string
    containing ``,``/``=`` cannot spoof extra args in logs or break parse_call round-trips."""
    if isinstance(v, str):
        return v if _BARE.match(v) and isinstance(_coerce(v), str) else json.dumps(v, ensure_ascii=False)
    return str(v)


def _split_args(inner: str) -> list[str]:
    """Split on commas outside double quotes (the quoting _format_value emits)."""
    parts, buf, in_quote, escaped = [], [], False, False
    for ch in inner:
        if in_quote:
            buf.append(ch)
            if escaped:
                escaped = False
            elif ch == "\\":
                escaped = True
            elif ch == '"':
                in_quote = False
        elif ch == '"':
            in_quote = True
            buf.append(ch)
        elif ch == ",":
            parts.append("".join(buf).strip())
            buf = []
        else:
            buf.append(ch)
    parts.append("".join(buf).strip())
    return parts


_CALL = re.compile(r"^\s*([a-z_][a-z0-9_]*)\s*(?:\((.*)\))?\s*$")


def parse_call(text: str, positional: dict[str, str] | None = None) -> SkillCall:
    """Parse planner shorthand such as ``walk_toward(red_block)`` or ``kick(foot=left)``.

    ``positional`` maps a skill name to the argument name used for a bare value. A skill takes at
    most one bare value; an extra value is an error rather than a silent overwrite, because a
    mistyped plan must be rejected, not executed against the wrong target.
    """
    m = _CALL.match(text)
    if not m:
        raise ValueError(f"cannot parse skill call: {text!r}")
    name, inner = m.group(1), (m.group(2) or "").strip()
    args: dict[str, Any] = {}
    positional_used = False
    if inner:
        for part in _split_args(inner):
            if "=" in part and not part.startswith('"'):
                k, v = (s.strip() for s in part.split("=", 1))
            else:
                k = (positional or {}).get(name)
                if k is None:
                    raise ValueError(f"{name} takes no positional argument: {text!r}")
                if positional_used:
                    raise ValueError(f"{name} takes one positional argument ({k}); name the extra "
                                     f"explicitly: {text!r}")
                positional_used = True
                v = part
            if k in args:
                raise ValueError(f"{name}: argument {k!r} given twice: {text!r}")
            args[k] = json.loads(v) if v.startswith('"') else _coerce(v.strip("'\""))
    return SkillCall(name, args)


def _coerce(v: str) -> Any:
    for cast in (int, float):
        try:
            return cast(v)
        except ValueError:
            pass
    return v
