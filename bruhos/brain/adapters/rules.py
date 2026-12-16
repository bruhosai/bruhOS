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


def _eat_drink_chew_swallow(s: str) -> bool:
    """True for a eat/drink/chew/swallow instruction no skill can express.

    No catalog skill takes such an argument, so planning only the
    supported half of a compound instruction would report success for
    work that never happened. A negated marker ("do not ...",
    "without ...", "never ...") is a prohibition, not a request, but
    the negator must govern the marker directly (only filler such as
    "ever"/"just"/"under any circumstances" in between): a negator on
    another verb, "not only", or a bare "No, ..." interjection does
    not suppress the guard.
    """
    for m in re.finditer(r"\b(?:eat|eats|eating|ate|drink|drinks|drinking|drank|chew|chews|chewing|chewed|swallow|swallows|swallowing|swallowed)\b", s):
        before = s[max(0, m.start() - 48):m.start()]
        if re.search(r"\bno\s{2,}(?:(?:ever|please|do|does|a|an|the|any|just|really|under|circumstances)\s+)*$", before):
            return True
        if re.search(r"\b(?:not|never|no|without|don t|do not|aren t|isn t|is not|are not)"
                     r"(?:\s+(?:ever|please|do|does|a|an|the|any|just|really|under|circumstances))*\s+$", before):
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
        # No catalog skill can eat/drink/chew/swallow. In a compound
        # instruction ("eat and wave") planning only the supported half
        # would report success for work that was never done, so plan
        # nothing instead. A negated marker ("do not eat, wave") is a
        # prohibition, not a request, so it does not block the rest.
        # A stop above still halts: safety first.
        if _eat_drink_chew_swallow(s):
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
