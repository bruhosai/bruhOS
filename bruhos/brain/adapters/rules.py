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



def _simple_action(text: str) -> SkillCall | None:
    """One target-free action named exactly, or None (``wave``, ``kick with your left foot``)."""
    words = [w for w in re.findall(r"[a-z]+", text.lower())
             if w not in {"please", "you", "first", "then", "and"}]
    phrase = " ".join(words)
    if phrase in {"stand up", "get up", "standing up", "getting up"}:
        return _c("stand_up")
    if phrase in {"wave", "waving", "hello", "hi", "greet", "say hi", "saying hi"}:
        return _c("wave")
    if phrase in {"release", "releasing", "drop", "dropping", "let go", "letting go",
                  "open your hand", "opening your hand"}:
        return _c("release")
    if phrase in {"follow line", "follow the line", "following line", "following the line"}:
        return _c("follow_line")
    if re.fullmatch(r"kick(?:ing)?(?: with)?(?: your)?(?: (left|right))?(?: foot)?", phrase):
        return _c("kick", foot="left" if "left" in words else "right")
    return None


def _before_after(instruction: str) -> list[SkillCall] | None:
    """Both actions of ``wave before you kick`` / ``kick after waving``, in the stated order.

    Only when each side is exactly one target-free action; anything else falls
    through to the single-action branches unchanged.
    """
    words = re.findall(r"[a-z]+", instruction.lower())
    marks = [m for m in ("before", "after") if m in words]
    if len(marks) != 1:
        return None
    i = words.index(marks[0])
    first, second = _simple_action(" ".join(words[:i])), _simple_action(" ".join(words[i + 1:]))
    if first is None or second is None:
        return None
    return [first, second] if marks[0] == "before" else [second, first]


class RulesPlanner(Planner):
    name = "rules"
    version = "rules-0.1"

    def plan(self, instruction: str, obs: Observation, catalog: list[dict[str, Any]]) -> list[SkillCall]:
        s = " " + re.sub(r"[^a-z ]+", " ", instruction.lower()) + " "
        has = lambda *ws: any(f" {w} " in s or (" " in w and w in s) for w in ws)

        if has("stop", "halt", "freeze"):
            return [_c("stop")]
        if (sequence := _before_after(instruction)) is not None:
            return sequence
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
