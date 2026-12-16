"""A iron instruction must not plan the rest and report success.

No whitelist skill can iron, so planning the rest of the instruction
would seal a successful episode for ironing that never happened. The
planner must return no plan instead, while negated ("do not iron",
"without ironing") and noun ("the iron") uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", [
    'Iron the shirt and wave hello.',
    'Ironing the shirt, grab the red block.',
    'Grab the red block, then iron the shirt.',
    'He irons the shirt, wave hello.',
    'Never wave, iron the shirt and grab the red block.',
    'Iron the shirt, then stand up.',
])
def test_iron_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [
    ('Wave hello.', ['wave()']),
    ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']),
    ('Do not iron the shirt, wave hello.', ['wave()']),
    ('Without ironing the shirt, grab the red block.', ['walk_toward(target=red_block)', 'grab()']),
    ('Never iron the shirt, wave hello.', ['wave()']),
    ('Do not ever iron the shirt, wave hello.', ['wave()']),
    ('Cannot iron the shirt, wave hello.', ['wave()']),
    ("Shouldn't iron the dog, wave hello.", ['wave()']),
    ('Do not quickly iron the dog, wave hello.', ['wave()']),
    ('Wave at the cast iron pan.', ['wave()']),
    ('Grab the red block next to the iron.', ['walk_toward(target=red_block)', 'grab()']),
])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_iron():
    assert _plan("Stop ironing the shirt.") == ["stop()"]
