"""Regression tests: "what are you looking at" plans the same bare detect as "what do you see"."""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.schemas import Observation


def _plan(text):
    obs = Observation(t=0.0, frame=0, holding=None)
    return [(c.skill, c.args) for c in RulesPlanner().plan(text, obs, [])]


@pytest.mark.parametrize("text", [
    "What are you looking at?",
    "What are you looking at right now?",
    "Hey, what are you looking at?",
    "Tell me, what are you looking at?",
    "What are you looking at, exactly?",
])
def test_what_are_you_looking_at_scans(text):
    assert _plan(text) == [("detect", {})]
    assert _plan(text) == _plan("What do you see?")
    assert _plan(text) == _plan("Look around.")


@pytest.mark.parametrize("text,expected", [
    ("What do you see?", [("detect", {})]),
    ("Look around.", [("detect", {})]),
    ("Look at the red block.", [("look_at", {"target": "red_block"})]),
    ("What were you looking at?", []),
    ("Looking at.", []),
])
def test_unchanged(text, expected):
    assert _plan(text) == expected
