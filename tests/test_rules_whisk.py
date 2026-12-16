"""A whisk instruction must not plan the rest and report success.

No whitelist skill can whisk, so planning the rest of the instruction
would seal a successful episode for whisking that never happened. The
planner must return no plan instead, while negated ("do not whisk",
"without whisking") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", [
    'Whisk the eggs and wave hello.',
    'Whisking the eggs, grab the red block.',
    'Grab the red block, then whisk the eggs.',
    'He whisks the eggs, wave hello.',
    'Never wave, whisk the eggs and grab the red block.',
    'Whisk the eggs, then stand up.',
])
def test_whisk_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [
    ('Wave hello.', ['wave()']),
    ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']),
    ('Do not whisk the eggs, wave hello.', ['wave()']),
    ('Without whisking the eggs, grab the red block.', ['walk_toward(target=red_block)', 'grab()']),
    ('Never whisk the eggs, wave hello.', ['wave()']),
    ('Do not ever whisk the eggs, wave hello.', ['wave()']),
    ('Cannot whisk the eggs, wave hello.', ['wave()']),
    ("Shouldn't whisk the eggs, wave hello.", ['wave()']),
    ('Do not quickly whisk the eggs, wave hello.', ['wave()']),
    ('Grab the red block next to a whisk.', ['walk_toward(target=red_block)', 'grab()']),
    ('Wave hello next to the whisk.', ['wave()']),
    ('Wave hello near the balloon whisk.', ['wave()']),
])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_whisk():
    assert _plan('Stop whisking the eggs.') == ["stop()"]
