"""A bathe instruction must not plan the rest and report success.

No whitelist skill can bathe, so planning the rest of the instruction
would seal a successful episode for bathing that never happened. The
planner must return no plan instead, while negated ("do not bathe",
"without bathing") uses plan exactly as before, and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", [
    'Bathe the dog and wave hello.',
    'Bathing the dog, grab the red block.',
    'Put the red block in the box, then bathe the dog.',
    'He bathes the dog, wave hello.',
    'Never wave, bathe the dog and grab the red block.',
    'Bathe the dog, then stand up.',
    'Bath the dog and wave hello.',
    'He baths the dog, wave hello.',
])
def test_bathe_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [
    ('Wave hello.', ['wave()']),
    ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']),
    ('Do not bathe the dog, wave hello.', ['wave()']),
    ('Without bathing the dog, grab the red block.', ['walk_toward(target=red_block)', 'grab()']),
    ('Never bathe the dog, wave hello.', ['wave()']),
    ('Do not ever bathe the dog, wave hello.', ['wave()']),
    ('Cannot bathe the dog, wave hello.', ['wave()']),
    ('Grab the red block next to the bath.', ['walk_toward(target=red_block)', 'grab()']),
    ('Wave hello after a bath.', ['wave()']),
])
def test_plain_and_negated_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_bathe():
    assert _plan("Stop bathing the dog.") == ["stop()"]
