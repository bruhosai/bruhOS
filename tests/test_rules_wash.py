"""A wash instruction must not plan the rest and report success.

No whitelist skill can wash, so planning the rest of the instruction
would seal a successful episode for washing that never happened. The
planner must return no plan instead, while negated ("do not wash",
"without washing") uses plan exactly as before, and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Wash the dishes and wave hello.', 'Washing the dishes, grab the red block.', 'Put the red block in the box, then wash the dishes.', 'He washes the dishes, wave hello.', 'Never wave, wash the dishes and grab the red block.', 'Wash the dishes, then stand up.'])
def test_wash_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [
    ("Wave hello.", ["wave()"]),
    ("Grab the red block.", ["walk_toward(target=red_block)", "grab()"]),
    ("Do not wash the dishes, wave hello.", ["wave()"]),
    ("Without washing the dishes, grab the red block.", ["walk_toward(target=red_block)", "grab()"]),
    ("Never wash the dishes, wave hello.", ["wave()"]),
    ("Do not ever wash the dishes, wave hello.", ["wave()"]),
    ("Cannot wash the dishes, wave hello.", ["wave()"]),
    ("Wave at the washing machine.", ["wave()"]),
])
def test_plain_and_negated_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_wash():
    assert _plan("Stop washing the dishes.") == ["stop()"]
