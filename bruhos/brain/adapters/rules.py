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


_SIMULTANEOUS = re.compile(r"\b(?:while|simultaneously|at the same time|at once)\b")
_ACTION_GROUPS = tuple(re.compile(p) for p in (
    r"\b(?:wave|waving)\b",
    r"\b(?:kick|kicking)\b",
    r"\b(?:stand up|standing up|get up|getting up)\b",
    r"\b(?:release|releasing|drop|dropping|let go)\b",
    r"\b(?:follow|following)\b",
    r"\b(?:grab|grabbing|pick up|picking up|take|taking)\b",
    r"\b(?:look|looking|face|facing|turn|turning)\b",
    r"\b(?:walk|walking|go|going|come|coming|approach|approaching|move|moving)\b",
    r"\b(?:put|putting|place|placing|bring|bringing|carry|carrying|throw|throwing)\b",
    r"\b(?:find|finding|locate|locating|search|searching|detect|detecting)\b",
))
_OTHER_SUBJECTS = {"i", "we", "he", "she", "they", "it"}


def _simultaneous(s: str) -> bool:
    """Two robot actions asked for at the same time ("wave while kicking").

    Skills run one at a time on one body, so no sequential plan honours the
    simultaneity; planning only the branch that happens to match first would
    report success for an instruction that was only half done. An action
    with another subject ("wave while I kick the ball") is not the robot's,
    and a single action with a timing phrase ("wave at the same time as
    me", "wave at once") still plans as before.
    """
    if not _SIMULTANEOUS.search(s):
        return False
    groups = 0
    for pattern in _ACTION_GROUPS:
        for m in pattern.finditer(s):
            before = s[: m.start()].split()
            if before and before[-1] in _OTHER_SUBJECTS:
                continue
            if len(before) >= 2 and before[-2] in _OTHER_SUBJECTS and before[-1] in {"am", "are", "is"}:
                continue
            groups += 1
            break
    return groups >= 2


def _c(skill: str, **args: Any) -> SkillCall:
    return SkillCall(skill, args)


class RulesPlanner(Planner):
    name = "rules"
    version = "rules-0.1"

    def plan(self, instruction: str, obs: Observation, catalog: list[dict[str, Any]]) -> list[SkillCall]:
        s = " " + re.sub(r"[^a-z ]+", " ", instruction.lower()) + " "
        has = lambda *ws: any(f" {w} " in s or (" " in w and w in s) for w in ws)

        if has("stop", "halt", "freeze"):
            return [_c("stop")]
        if _simultaneous(s):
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
