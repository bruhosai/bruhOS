"""A bake instruction must not plan the rest and report success.

No whitelist skill can bake, so planning the rest of the instruction
would seal a successful episode for baking that never happened. The
planner must return no plan instead, while negated ("do not bake",
"without baking") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", [
    'Bake the bread and wave hello.',
    'Baking the bread, grab the red block.',
    'Grab the red block, then bake the bread.',
    'He bakes the bread, wave hello.',
    'Never wave, bake the bread and grab the red block.',
    'Bake the bread, then stand up.',
])
def test_bake_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [
    ('Wave hello.', ['wave()']),
    ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']),
    ('Do not bake the bread, wave hello.', ['wave()']),
    ('Without baking the bread, grab the red block.', ['walk_toward(target=red_block)', 'grab()']),
    ('Never bake the bread, wave hello.', ['wave()']),
    ('Do not ever bake the bread, wave hello.', ['wave()']),
    ('Cannot bake the bread, wave hello.', ['wave()']),
    ("Shouldn't bake the bread, wave hello.", ['wave()']),
    ('Do not quickly bake the bread, wave hello.', ['wave()']),
    ('Wave hello at the bake sale.', ['wave()']),
    ('Grab the red block next to a bake sale.', ['walk_toward(target=red_block)', 'grab()']),
    ('Wave hello near baked beans.', ['wave()']),
])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_bake():
    assert _plan('Stop baking the bread.') == ["stop()"]
