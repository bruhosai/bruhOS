"""A read instruction must not plan the rest and report success.

No whitelist skill can read, so planning the rest of the instruction
would seal a successful episode for reading that never happened. The
planner must return no plan instead, while negated ("do not read",
"without reading") uses plan exactly as before, and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", [
    "Read the sign and wave hello.",
    "Reading the sign, grab the red block.",
    "Put the red block in the box, then read the sign.",
    "He reads the sign, wave hello.",
    "Never wave, read the sign and grab the red block.",
    "Read the sign, then stand up."
])
def test_read_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [
    ("Wave hello.", ["wave()"]),
    ("Grab the red block.", ["walk_toward(target=red_block)", "grab()"]),
    ("Do not read the sign, wave hello.", ["wave()"]),
    ("Without reading the sign, grab the red block.", ["walk_toward(target=red_block)", "grab()"]),
    ("Never read the sign, wave hello.", ["wave()"]),
    ("Do not ever read the sign, wave hello.", ["wave()"]),
    ("Cannot read the sign, wave hello.", ["wave()"]),
    ("Grab the red block by the sign that reads exit.", ["walk_toward(target=red_block)", "grab()"]),
])
def test_plain_and_negated_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_read():
    assert _plan("Stop reading.") == ["stop()"]
