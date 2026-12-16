"""A toast instruction must not plan the rest and report success.

No whitelist skill can toast, so planning the rest of the instruction
would seal a successful episode for toasting that never happened. The
planner must return no plan instead, while negated ("do not toast",
"without toasting") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", [
    'Toast the bread and wave hello.',
    'Toasting the bread, grab the red block.',
    'Grab the red block, then toast the bread.',
    'He toasts the bread, wave hello.',
    'Never wave, toast the bread and grab the red block.',
    'Toast the bread, then stand up.',
])
def test_toast_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [
    ('Wave hello.', ['wave()']),
    ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']),
    ('Do not toast the bread, wave hello.', ['wave()']),
    ('Without toasting the bread, grab the red block.', ['walk_toward(target=red_block)', 'grab()']),
    ('Never toast the bread, wave hello.', ['wave()']),
    ('Do not ever toast the bread, wave hello.', ['wave()']),
    ('Cannot toast the bread, wave hello.', ['wave()']),
    ("Shouldn't toast the bread, wave hello.", ['wave()']),
    ('Do not quickly toast the bread, wave hello.', ['wave()']),
    ('Grab the red block next to the toast.', ['walk_toward(target=red_block)', 'grab()']),
    ('Wave hello after a toast.', ['wave()']),
    ('Wave hello near avocado toast.', ['wave()']),
])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_toast():
    assert _plan('Stop toasting the bread.') == ["stop()"]
