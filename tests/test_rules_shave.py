"""A shave instruction must not plan the rest and report success.

No whitelist skill can shave, so planning the rest of the instruction
would seal a successful episode for shaving that never happened. The
planner must return no plan instead, while negated ("do not shave",
"without shaving") uses plan exactly as before, and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", [
    'Shave your beard and wave hello.',
    'Shaving your beard, grab the red block.',
    'Put the red block in the box, then shave your beard.',
    'He shaves your beard, wave hello.',
    'Never wave, shave your beard and grab the red block.',
    'Shave your beard, then stand up.',
    'Give me a shave and wave hello.',
    'Give the dog a shave and wave hello.',
])
def test_shave_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [
    ('Wave hello.', ['wave()']),
    ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']),
    ('Do not shave your beard, wave hello.', ['wave()']),
    ('Without shaving your beard, grab the red block.', ['walk_toward(target=red_block)', 'grab()']),
    ('Never shave your beard, wave hello.', ['wave()']),
    ('Do not ever shave your beard, wave hello.', ['wave()']),
    ('Cannot shave your beard, wave hello.', ['wave()']),
    ('Wave hello after a shave.', ['wave()']),
])
def test_plain_and_negated_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_shave():
    assert _plan("Stop shaving your beard.") == ["stop()"]
