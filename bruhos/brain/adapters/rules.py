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


def _first_delivery_dest(s: str):
    """First `into|to <container>` match that names a destination: skips a `to`
    that belongs to a relative-location phrase such as `next to the box`."""
    for m in re.finditer(r"\b(into|to)\s+(the\s+)?(box|bin|basket)\b", s):
        words = s[: m.start()].split()
        if m.group(1) == "to" and words and words[-1] in ("next", "closest", "adjacent", "nearest", "close"):
            continue
        return m
    return None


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

        into_box = re.search(r"\b(in|into|inside|to)\s+(the\s+)?(box|bin|basket)\b", s)
        into_box_dir = _first_delivery_dest(s)
        dest_head = s[: into_box_dir.start()] if into_box_dir else ""
        dest_tail = s[into_box_dir.end():] if into_box_dir else ""
        neg_words = r"\b(without|don t|dont|not|never)\b"
        release_words = r"\b(dropp?\w*|releas\w*|let go|put down|leav\w*)\b"
        tail_release_neg = bool(into_box_dir and re.search(neg_words + r".{0,24}?" + release_words, dest_tail))
        take_get_negated = bool(into_box_dir and (re.search(neg_words, dest_head) or tail_release_neg))
        if take_get_box_ok := (into_box_dir and not take_get_negated and has("take", "get")):
            obj = _target(dest_head)
            if obj in (None, "line") or " it " in dest_head:
                if obs.holding:
                    return [_c("walk_toward", target="box"), _c("release")]
                obj = obj if obj not in (None, "line") else "block"
            return [_c("detect", target=obj), _c("walk_toward", target=obj), _c("grab"),
                    _c("walk_toward", target="box"), _c("release")]
        if (has("put", "place", "drop", "bring", "move", "carry", "throw") and into_box
                and not (take_get_negated and has("take", "get"))):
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
        if (has("drop", "release", "let go", "open your hand")
                and not (take_get_negated and has("take", "get"))):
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
