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


def _carrying_plan(s: str, obs: Observation) -> list[SkillCall] | None:
    """Plan "go to <destination> carrying/holding <object>" (either word order).

    The destination and the load are different objects: collapsing them into one
    target walks to the load alone (or to a colour/noun mix of the two) and reports
    success without ever carrying anything to the destination. Returns None when
    the instruction is not of this shape, and [] when it is but cannot be done
    as asked (a different object is already in hand, or the load cannot be grabbed).
    """
    m = re.search(r"\b(?:walk|go|come|move|head|travel|return)\s+to\s+(.+?)\s+"
                  r"(?:carrying|holding)\s+(.+?)\s*$", s)
    if m:
        dest_text, load_text = m.group(1), m.group(2)
    else:
        m = re.search(r"\b(?:walk|go|come|move|head|travel|return)\s+"
                      r"(?:carrying|holding)\s+(.+?)\s+to\s+(.+?)\s*$", s)
        if not m:
            m = re.search(r"\b(?:walk|go|come|move|head|travel|return)\s+to\s+(.+?)\s+"
                          r"with\s+(.+?)\s+in your hand\s*$", s)
            if not m:
                return None
            dest_text, load_text = m.group(1), m.group(2)
        else:
            load_text, dest_text = m.group(1), m.group(2)
    dest, load = _target(dest_text), _target(load_text)
    if dest in (None, "line") or load in (None, "line") or dest == load:
        return []
    if obs.holding:
        held = obs.holding
        if held == load or held.startswith(load + "_") or held.endswith("_" + load):
            return [_c("walk_toward", target=dest)]
        return []
    if load == "box":
        return []
    return [_c("detect", target=load), _c("walk_toward", target=load), _c("grab"),
            _c("walk_toward", target=dest)]


class RulesPlanner(Planner):
    name = "rules"
    version = "rules-0.1"

    def plan(self, instruction: str, obs: Observation, catalog: list[dict[str, Any]]) -> list[SkillCall]:
        s = " " + re.sub(r"[^a-z ]+", " ", instruction.lower()) + " "
        has = lambda *ws: any(f" {w} " in s or (" " in w and w in s) for w in ws)

        if has("stop", "halt", "freeze"):
            return [_c("stop")]
        if has("stand up", "get up", "get back up"):
            return [_c("stand_up")]

        carrying = _carrying_plan(s, obs)
        if carrying is not None:
            return carrying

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
