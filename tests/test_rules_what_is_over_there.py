"""Regression tests: "what is over there" plans the same bare detect as "what do you see"."""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.schemas import Observation


def _plan(text):
    obs = Observation(t=0.0, frame=0, holding=None)
    return [(c.skill, c.args) for c in RulesPlanner().plan(text, obs, [])]


@pytest.mark.parametrize("text", [
    "What is over there?",
    "What is over there now?",
    "So, what is over there?",
    "Tell me, what is over there?",
    "What is over there, exactly?",
])
def test_what_is_over_there_scans(text):
    assert _plan(text) == [("detect", {})]
    assert _plan(text) == _plan("What do you see?")
    assert _plan(text) == _plan("Look around.")


@pytest.mark.parametrize("text,expected", [
    ("What do you see?", [("detect", {})]),
    ("Look around.", [("detect", {})]),
    ("Look at the red block.", [("look_at", {"target": "red_block"})]),
    ("What was over there?", []),
    ("Over there.", []),
])
def test_unchanged(text, expected):
    assert _plan(text) == expected
