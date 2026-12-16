"""Simultaneous actions: skills run one at a time, so "wave while kicking"
must not plan only the first matching branch and report success."""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.schemas import Observation


def _plan(text):
    return [(c.skill, c.args) for c in RulesPlanner().plan(text, Observation(t=0, frame=0), [])]


@pytest.mark.parametrize("text", [
    "Wave while kicking.",
    "Kick the ball while waving.",
    "While waving, kick the ball.",
    "Wave while you kick.",
    "Stand up while waving.",
    "Put the red block in the box while waving.",
    "Look at the red block while walking to the box.",
    "Follow the line while looking for the box.",
    "Wave and kick at the same time.",
    "Wave and kick simultaneously.",
])
def test_simultaneous_actions_have_no_plan(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [
    ("Wave.", [("wave", {})]),
    ("Wave while I count to three.", [("wave", {})]),
    ("Wave at the same time as me.", [("wave", {})]),
    ("Wave at once.", [("wave", {})]),
    ("Stop while waving.", [("stop", {})]),
    ("Stand up.", [("stand_up", {})]),
    ("Follow the line.", [("follow_line", {})]),
    ("Kick the ball while I wave.", [("walk_toward", {"target": "ball", "stop_distance_m": 0.12}),
                                      ("kick", {"foot": "right"})]),
    ("Kick the ball while I am waving.", [("walk_toward", {"target": "ball", "stop_distance_m": 0.12}),
                                          ("kick", {"foot": "right"})]),
    ("Pick up the red block.", [("walk_toward", {"target": "red_block"}), ("grab", {})]),
])
def test_single_action_instructions_still_plan(text, expected):
    assert _plan(text) == expected
