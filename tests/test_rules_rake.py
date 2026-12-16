"""A rake instruction must not plan the rest and report success.

No whitelist skill can rake, so planning the rest of the instruction
would seal a successful episode for raking that never happened. The
planner must return no plan instead, while negated ("do not rake",
"without raking") and noun ("the rake") uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", [
    'Rake the leaves and wave hello.',
    'Raking the leaves, grab the red block.',
    'Grab the red block, then rake the leaves.',
    'He rakes the leaves, wave hello.',
    'Never wave, rake the leaves and grab the red block.',
    'Rake the leaves, then stand up.',
])
def test_rake_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [
    ('Wave hello.', ['wave()']),
    ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']),
    ('Do not rake the leaves, wave hello.', ['wave()']),
    ('Without raking the leaves, grab the red block.', ['walk_toward(target=red_block)', 'grab()']),
    ('Never rake the leaves, wave hello.', ['wave()']),
    ('Do not ever rake the leaves, wave hello.', ['wave()']),
    ('Cannot rake the leaves, wave hello.', ['wave()']),
    ("Shouldn't rake the dog, wave hello.", ['wave()']),
    ('Do not quickly rake the dog, wave hello.', ['wave()']),
    ('Wave hello by the garden rake.', ['wave()']),
    ('Grab the red block next to the rake.', ['walk_toward(target=red_block)', 'grab()']),
])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_rake():
    assert _plan("Stop raking the leaves.") == ["stop()"]
