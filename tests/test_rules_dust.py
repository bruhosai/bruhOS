"""A dust instruction must not plan the rest and report success.

No whitelist skill can dust, so planning the rest of the instruction
would seal a successful episode for dusting that never happened. The
planner must return no plan instead, while negated ("do not dust",
"without dusting") and noun ("the dust") uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", [
    'Dust the shelf and wave hello.',
    'Dusting the shelf, grab the red block.',
    'Grab the red block, then dust the shelf.',
    'He dusts the shelf, wave hello.',
    'Never wave, dust the shelf and grab the red block.',
    'Dust the shelf, then stand up.',
])
def test_dust_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [
    ('Wave hello.', ['wave()']),
    ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']),
    ('Do not dust the shelf, wave hello.', ['wave()']),
    ('Without dusting the shelf, grab the red block.', ['walk_toward(target=red_block)', 'grab()']),
    ('Never dust the shelf, wave hello.', ['wave()']),
    ('Do not ever dust the shelf, wave hello.', ['wave()']),
    ('Cannot dust the shelf, wave hello.', ['wave()']),
    ("Shouldn't dust the dog, wave hello.", ['wave()']),
    ('Do not quickly dust the dog, wave hello.', ['wave()']),
    ('Wave by the saw dust pile.', ['wave()']),
    ('Grab the red block next to the dust.', ['walk_toward(target=red_block)', 'grab()']),
])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_dust():
    assert _plan("Stop dusting the shelf.") == ["stop()"]
