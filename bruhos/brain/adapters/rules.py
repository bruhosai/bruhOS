"""Offline English planner. No model, no network — the baseline every other brain is compared to."""

from __future__ import annotations

import re
from typing import Any

from bruhos.brain.base import Planner
from bruhos.schemas import Observation, SkillCall

COLORS = {"red", "blue", "green", "yellow", "black", "white", "orange", "purple"}
NOUNS = {"block": "block", "cube": "block", "brick": "block", "box": "box", "bin": "box",
         "basket": "box", "ball": "ball", "line": "line"}


def _target(text: str) -> str | None:
    words = re.findall(r"[a-z]+", text.lower())
    color = next((w for w in words if w in COLORS), None)
    nouns = [NOUNS[w] for w in words if w in NOUNS]
    noun = next((n for n in nouns if n != "box"), "box" if "box" in nouns else None)
    if color and noun:
        return f"{color}_{noun}"
    return color or noun


def _c(skill: str, **args: Any) -> SkillCall:
    return SkillCall(skill, args)

_NUM = (r"(?:one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|"
        r"fifteen|twenty|thirty|forty|fifty|sixty|few|several|couple(?:\s+of)?)")
_UNIT = r"(?:seconds?|minutes?|hours?|moments?|meters?|metres?|centimeters?|centimetres?|feet|foot|yards?|inches|inch)"
_EXTENT = re.compile(
    r"\b(?:halfway|partway)\b"
    r"|\bfor\s+(?:a\s+|an\s+|the\s+next\s+|next\s+)?" + _NUM + r"?\s*" + _UNIT + r"\b(?!\s+time\b)"
    r"|\bwithin\s+(?:a\s+|an\s+)?" + _NUM + r"?\s*"
    r"(?:meters?|metres?|centimeters?|centimetres?|feet|foot|yards?|inches|inch)\b"
    r"|\b" + _NUM + r"\s+(?:meters?|metres?|feet|foot|yards?)\s+(?:from|short\s+of)\b")


def _bounded_extent(s: str) -> bool:
    """True when an explicit distance/duration bound is named.

    No whitelist skill can stop halfway, walk only two metres, stay a
    metre away, or wave/hold/look for ten seconds: walk_toward takes only
    a target/stop distance the planner never derives from the bound,
    follow_line only a step count, kick only a foot, and
    grab/release/wave/stand_up/look_at take no duration. Planning the
    skill anyway runs it to completion and reports success for a
    different extent than asked. Digits are stripped before planning, so
    "for 10 seconds" arrives as "for seconds" and still matches. A
    negated bound ("not halfway") does not fire, and "for me" / "for the
    second time" name no bound.
    """
    for m in _EXTENT.finditer(s):
        before = s[max(0, m.start() - 20):m.start()]
        if re.search(r"\b(not|no|never)\s+(?:only\s+)?$", before):
            continue
        return True
    return False


class RulesPlanner(Planner):
    name = "rules"
    version = "rules-0.1"

    def plan(self, instruction: str, obs: Observation, catalog: list[dict[str, Any]]) -> list[SkillCall]:
        s = " " + re.sub(r"[^a-z ]+", " ", instruction.lower()) + " "
        has = lambda *ws: any(f" {w} " in s or (" " in w and w in s) for w in ws)

        if has("stop", "halt", "freeze"):
            return [_c("stop")]
        if _bounded_extent(s):
            return []
        if has("stand up", "get up", "get back up"):
            return [_c("stand_up")]

        into_box = re.search(r"\b(in|into|inside|to)\s+(the\s+)?(box|bin|basket)\b", s)
        if has("put", "place", "drop", "bring", "move", "carry", "throw") and into_box:
            obj = _target(s[: into_box.start()])
            if obj in (None, "line") or has(" it "):
                if obs.holding:
                    return [_c("walk_toward", target="box"), _c("release")]
                obj = obj if obj not in (None, "line") else "block"
            return [_c("detect", target=obj), _c("walk_toward", target=obj), _c("grab"),
                    _c("walk_toward", target="box"), _c("release")]

        if has("kick"):
            foot = "left" if has("left") else "right"
            if has("ball"):
                return [_c("walk_toward", target=_target(s) or "ball", stop_distance_m=0.12), _c("kick", foot=foot)]
            return [_c("kick", foot=foot)]
        if has("follow"):
            return [_c("follow_line")]
        if has("wave", "hello", "hi", "greet", "say hi"):
            return [_c("wave")]
        if has("drop", "release", "let go", "open your hand"):
            return [_c("release")]

        obj = _target(s)
        if has("pick up", "grab", "take", "get", "hold") and obj:
            return [_c("walk_toward", target=obj), _c("grab")]
        if has("walk", "go", "come", "approach", "move") and obj:
            return [_c("walk_toward", target=obj)]
        if has("look", "face", "turn") and obj:
            return [_c("look_at", target=obj)]
        if has("find", "where", "locate", "search", "detect", "see") and obj:
            return [_c("detect", target=obj)]
        if has("what do you see", "look around", "what s around", "scan"):
            return [_c("detect")]
        return []
