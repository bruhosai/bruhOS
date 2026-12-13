"""Offline English planner. No model, no network — the baseline every other brain is compared to."""

from __future__ import annotations

import re
from dataclasses import replace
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


class RulesPlanner(Planner):
    name = "rules"
    version = "rules-0.1"

    def plan(self, instruction: str, obs: Observation, catalog: list[dict[str, Any]]) -> list[SkillCall]:
        segments = [seg.strip() for seg in re.split(r"\band\b", instruction.lower())]
        targeted = any(set(re.findall(r"[a-z]+", seg)) & (COLORS | set(NOUNS)) for seg in segments)
        if len(segments) > 1 and all(segments) and targeted:
            # A compound instruction naming a target ("Pick up the red block and
            # wave.") used to match whichever single branch fired first -- the
            # wave -- and report success with the pickup never planned. Plan
            # every segment in order instead, tracking the hand across segments
            # so "pick up X and put it in the box" does not re-fetch X. A
            # segment with no plan refuses the whole instruction rather than
            # executing a partial compound and reporting success. Target-free
            # compounds ("wave and kick") fall through to the branches below.
            if len(segments) > 8:
                return []
            calls: list[SkillCall] = []
            holding = obs.holding
            for i, seg in enumerate(segments):
                seg_calls = self._plan_one(seg, replace(obs, holding=holding))
                if not seg_calls:
                    return []
                if any(c.skill == "stop" for c in seg_calls) and i != len(segments) - 1:
                    return [_c("stop")]     # stop keeps its priority over later segments
                target = None
                for c in seg_calls:
                    if c.skill == "walk_toward":
                        target = c.args.get("target", target)
                    elif c.skill == "grab":
                        holding = target or holding or "object"
                    elif c.skill == "release":
                        holding = None
                calls.extend(seg_calls)
            return calls
        return self._plan_one(instruction, obs)

    def _plan_one(self, instruction: str, obs: Observation) -> list[SkillCall]:
        s = " " + re.sub(r"[^a-z ]+", " ", instruction.lower()) + " "
        has = lambda *ws: any(f" {w} " in s or (" " in w and w in s) for w in ws)

        if has("stop", "halt", "freeze"):
            return [_c("stop")]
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
