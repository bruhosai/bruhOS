"""Regression tests: "what is next to you" plans the same bare detect as "what do you see"."""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.schemas import Observation


def _plan(text):
    obs = Observation(t=0.0, frame=0, holding=None)
    return [(c.skill, c.args) for c in RulesPlanner().plan(text, obs, [])]


@pytest.mark.parametrize("text", [
    "What is next to you?",
    "What is next to you now?",
    "So, what is next to you?",
    "Tell me, what is next to you?",
    "What is next to you, exactly?",
])
def test_what_is_next_to_you_scans(text):
    assert _plan(text) == [("detect", {})]
    assert _plan(text) == _plan("What do you see?")
    assert _plan(text) == _plan("Look around.")


@pytest.mark.parametrize("text,expected", [
    ("What do you see?", [("detect", {})]),
    ("Look around.", [("detect", {})]),
    ("Look at the red block.", [("look_at", {"target": "red_block"})]),
    ("What was next to you?", []),
    ("Next to you.", []),
])
def test_unchanged(text, expected):
    assert _plan(text) == expected
