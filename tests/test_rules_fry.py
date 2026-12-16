"""A fry instruction must not plan the rest and report success.

No whitelist skill can fry, so planning the rest of the instruction
would seal a successful episode for frying that never happened. The
planner must return no plan instead, while negated ("do not fry",
"without frying") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", [
    'Fry the eggs and wave hello.',
    'Frying the eggs, grab the red block.',
    'Grab the red block, then fry the eggs.',
    'He fries the eggs, wave hello.',
    'Never wave, fry the eggs and grab the red block.',
    'Fry the eggs, then stand up.',
])
def test_fry_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [
    ('Wave hello.', ['wave()']),
    ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']),
    ('Do not fry the eggs, wave hello.', ['wave()']),
    ('Without frying the eggs, grab the red block.', ['walk_toward(target=red_block)', 'grab()']),
    ('Never fry the eggs, wave hello.', ['wave()']),
    ('Do not ever fry the eggs, wave hello.', ['wave()']),
    ('Cannot fry the eggs, wave hello.', ['wave()']),
    ("Shouldn't fry the eggs, wave hello.", ['wave()']),
    ('Do not quickly fry the eggs, wave hello.', ['wave()']),
    ('Grab the red block next to a french fry.', ['walk_toward(target=red_block)', 'grab()']),
    ('Wave hello next to the french fries.', ['wave()']),
    ('Wave hello near the curly fries.', ['wave()']),
])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_fry():
    assert _plan('Stop frying the eggs.') == ["stop()"]
