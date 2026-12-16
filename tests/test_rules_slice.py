"""A slice instruction must not plan the rest and report success.

No whitelist skill can slice, so planning the rest of the instruction
would seal a successful episode for slicing that never happened. The
planner must return no plan instead, while negated ("do not slice",
"without slicing") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", [
    'Slice the bread and wave hello.',
    'Slicing the bread, grab the red block.',
    'Grab the red block, then slice the bread.',
    'He slices the bread, wave hello.',
    'Never wave, slice the bread and grab the red block.',
    'Slice the bread, then stand up.',
])
def test_slice_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [
    ('Wave hello.', ['wave()']),
    ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']),
    ('Do not slice the bread, wave hello.', ['wave()']),
    ('Without slicing the bread, grab the red block.', ['walk_toward(target=red_block)', 'grab()']),
    ('Never slice the bread, wave hello.', ['wave()']),
    ('Do not ever slice the bread, wave hello.', ['wave()']),
    ('Cannot slice the bread, wave hello.', ['wave()']),
    ("Shouldn't slice the bread, wave hello.", ['wave()']),
    ('Do not quickly slice the bread, wave hello.', ['wave()']),
    ('Grab the red block next to a slice of bread.', ['walk_toward(target=red_block)', 'grab()']),
    ('Wave hello next to the slice.', ['wave()']),
    ('Wave hello near the pizza slice.', ['wave()']),
])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_slice():
    assert _plan('Stop slicing the bread.') == ["stop()"]
