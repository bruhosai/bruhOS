"""A vacuum instruction must not plan the rest and report success.

No whitelist skill can vacuum, so planning the rest of the instruction
would seal a successful episode for vacuuming that never happened. The
planner must return no plan instead, while negated ("do not vacuum",
"without vacuuming") uses plan exactly as before, and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", [
    'Vacuum the floor and wave hello.',
    'Vacuuming the floor, grab the red block.',
    'Put the red block in the box, then vacuum the floor.',
    'He vacuums the floor, wave hello.',
    'Never wave, vacuum the floor and grab the red block.',
    'Vacuum the floor, then stand up.',
    'Use the vacuum and wave hello.',
    'Turn on the vacuum and wave hello.',
])
def test_vacuum_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [
    ('Wave hello.', ['wave()']),
    ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']),
    ('Do not vacuum the floor, wave hello.', ['wave()']),
    ('Without vacuuming the floor, grab the red block.', ['walk_toward(target=red_block)', 'grab()']),
    ('Never vacuum the floor, wave hello.', ['wave()']),
    ('Do not ever vacuum the floor, wave hello.', ['wave()']),
    ('Cannot vacuum the floor, wave hello.', ['wave()']),
    ('Grab the red block next to the vacuum.', ['walk_toward(target=red_block)', 'grab()']),
])
def test_plain_and_negated_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_vacuum():
    assert _plan("Stop vacuuming the floor.") == ["stop()"]
