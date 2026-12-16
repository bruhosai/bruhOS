"""A hit instruction must not plan the rest and report success.

No whitelist skill can hit, so planning the rest of the instruction
would seal a successful episode for hitting that never happened. The
planner must return no plan instead, while negated ("do not hit",
"without hitting") uses plan exactly as before, and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", [
    "Hit the box and wave hello.",
    "Hitting the red ball, grab the red block.",
    "Put the red block in the box, then hit it.",
    "He hits the box, wave hello.",
    "Never wave, hit the box and grab the red block.",
    "Hit the box, then stand up."
])
def test_hit_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [
    ("Wave hello.", ["wave()"]),
    ("Grab the red block.", ["walk_toward(target=red_block)", "grab()"]),
    ("Do not hit the box, wave hello.", ["wave()"]),
    ("Without hitting the box, grab the red block.", ["walk_toward(target=red_block)", "grab()"]),
    ("Never hit the box, wave hello.", ["wave()"]),
    ("Do not ever hit the box, wave hello.", ["wave()"]),
    ("Cannot hit the box, wave hello.", ["wave()"]),
    ("Grab the red block that hit the box.", ["walk_toward(target=red_block)", "grab()"]),
])
def test_plain_and_negated_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_hit():
    assert _plan("Stop hitting.") == ["stop()"]
