"""A punch instruction must not plan the rest and report success.

No whitelist skill can punch, so planning the rest of the instruction
would seal a successful episode for punching that never happened. The
planner must return no plan instead, while negated ("do not punch",
"without punching") uses plan exactly as before, and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", [
    "Punch the box and wave hello.",
    "Punching the red ball, grab the red block.",
    "Put the red block in the box, then punch it.",
    "He punches the box, wave hello.",
    "Never wave, punch the box and grab the red block.",
    "Punch the box, then stand up.",
])
def test_punch_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [
    ("Wave hello.", ["wave()"]),
    ("Grab the red block.", ["walk_toward(target=red_block)", "grab()"]),
    ("Do not punch the box, wave hello.", ["wave()"]),
    ("Without punching the box, grab the red block.", ["walk_toward(target=red_block)", "grab()"]),
    ("Never punch the box, wave hello.", ["wave()"]),
    ("Do not ever punch the box, wave hello.", ["wave()"]),
    ("Cannot punch the box, wave hello.", ["wave()"]),
])
def test_plain_and_negated_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_punch():
    assert _plan("Stop punching.") == ["stop()"]
