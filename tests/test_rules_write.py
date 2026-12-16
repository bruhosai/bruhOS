"""A write instruction must not plan the rest and report success.

No whitelist skill can write, so planning the rest of the instruction
would seal a successful episode for writing that never happened. The
planner must return no plan instead, while negated ("do not write",
"without writing") uses plan exactly as before, and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", [
    "Write your name and wave hello.",
    "Writing your name, grab the red block.",
    "Put the red block in the box, then write your name.",
    "He writes his name, wave hello.",
    "Never wave, write your name and grab the red block.",
    "Write your name, then stand up."
])
def test_write_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [
    ("Wave hello.", ["wave()"]),
    ("Grab the red block.", ["walk_toward(target=red_block)", "grab()"]),
    ("Do not write your name, wave hello.", ["wave()"]),
    ("Without writing your name, grab the red block.", ["walk_toward(target=red_block)", "grab()"]),
    ("Never write your name, wave hello.", ["wave()"]),
    ("Do not ever write your name, wave hello.", ["wave()"]),
    ("Cannot write your name, wave hello.", ["wave()"]),
    ("Grab the red block with the written label.", ["walk_toward(target=red_block)", "grab()"]),
])
def test_plain_and_negated_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_write():
    assert _plan("Stop writing.") == ["stop()"]
