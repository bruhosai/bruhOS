"""A pat instruction must not plan the rest and report success.

No whitelist skill can pat, so planning the rest of the instruction
would seal a successful episode for patting that never happened. The
planner must return no plan instead, while negated ("do not pat",
"without patting") uses plan exactly as before, and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", [
    "Pat the box and wave hello.",
    "Patting the red ball, grab the red block.",
    "Put the red block in the box, then pat it.",
    "He pats the box, wave hello.",
    "Never wave, pat the box and grab the red block.",
    "Pat the box, then stand up."
])
def test_pat_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [
    ("Wave hello.", ["wave()"]),
    ("Grab the red block.", ["walk_toward(target=red_block)", "grab()"]),
    ("Do not pat the box, wave hello.", ["wave()"]),
    ("Without patting the box, grab the red block.", ["walk_toward(target=red_block)", "grab()"]),
    ("Never pat the box, wave hello.", ["wave()"]),
    ("Do not ever pat the box, wave hello.", ["wave()"]),
    ("Cannot pat the box, wave hello.", ["wave()"]),
    ("Wave hello to Pat.", ["wave()"]),
])
def test_plain_and_negated_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_pat():
    assert _plan("Stop patting.") == ["stop()"]
