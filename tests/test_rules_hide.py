"""A hide instruction must not plan the rest and report success.

No whitelist skill can hide, so planning the rest of the instruction
would seal a successful episode for hiding that never happened. The
planner must return no plan instead, while negated ("do not hide",
"without hiding") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", [
    'Hide the block and wave hello.',
    'Hiding the block, grab the red block.',
    'Grab the red block, then hide the block.',
    'He hides the block, wave hello.',
    'Never wave, hide the block and grab the red block.',
    'Hide the block, then stand up.',
])
def test_hide_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [
    ('Wave hello.', ['wave()']),
    ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']),
    ('Do not hide the block, wave hello.', ['wave()']),
    ('Without hiding the block, grab the red block.', ['walk_toward(target=red_block)', 'grab()']),
    ('Never hide the block, wave hello.', ['wave()']),
    ('Do not ever hide the block, wave hello.', ['wave()']),
    ('Cannot hide the block, wave hello.', ['wave()']),
    ("Shouldn't hide the block, wave hello.", ['wave()']),
    ('Do not quickly hide the block, wave hello.', ['wave()']),
    ('Grab the red block next to the hide.', ['walk_toward(target=red_block)', 'grab()']),
    ('Wave hello at the hiding place.', ['wave()']),
    ('Grab the hidden block.', ['walk_toward(target=block)', 'grab()']),
    ('Wave hello, he hid the block.', ['wave()']),
])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_hide():
    assert _plan('Stop hiding the block.') == ["stop()"]
