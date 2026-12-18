import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.schemas import Observation


def _plan(text):
    obs = Observation(t=0.0, frame=0, holding=None)
    return [(c.skill, c.args) for c in RulesPlanner().plan(text, obs, [])]


@pytest.mark.parametrize("text", [
    "What grabs your attention?",
    "Hey, what grabs your attention?",
    "What grabs your attention here?",
    "What grabs your attention around you?",
    "What grabs your attention nearby?",
])
def test_what_grabs_your_attention_plans_scan(text):
    assert _plan(text) == [("detect", {})]
    assert _plan(text) == _plan("What do you see?")
    assert _plan(text) == _plan("Look around.")


@pytest.mark.parametrize("text,expected", [
    ("What do you see?", [("detect", {})]),
    ("Look around.", [("detect", {})]),
    ("Look at the red block.", [("look_at", {"target": "red_block"})]),
    ("Take the red block.", [("walk_toward", {"target": "red_block"}), ("grab", {})]),
    ("What red block grabs your attention?", []),
])
def test_unchanged_forms(text, expected):
    assert _plan(text) == expected
