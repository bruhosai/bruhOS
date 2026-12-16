"""A shower instruction must not plan the rest and report success.

No whitelist skill can shower, so planning the rest of the instruction
would seal a successful episode for showering that never happened. The
planner must return no plan instead, while negated ("do not shower",
"without showering") and noun ("the shower") uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", [
    'Shower the dog and wave hello.',
    'Showering the dog, grab the red block.',
    'Grab the red block, then shower the dog.',
    'He showers the dog, wave hello.',
    'Never wave, shower the dog and grab the red block.',
    'Shower the dog, then stand up.',
])
def test_shower_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [
    ('Wave hello.', ['wave()']),
    ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']),
    ('Do not shower the dog, wave hello.', ['wave()']),
    ('Without showering the dog, grab the red block.', ['walk_toward(target=red_block)', 'grab()']),
    ('Never shower the dog, wave hello.', ['wave()']),
    ('Do not ever shower the dog, wave hello.', ['wave()']),
    ('Cannot shower the dog, wave hello.', ['wave()']),
    ("Shouldn't shower the dog, wave hello.", ['wave()']),
    ('Do not quickly shower the dog, wave hello.', ['wave()']),
    ('Wave hello at the baby shower.', ['wave()']),
    ('Wave hello after a shower.', ['wave()']),
])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_shower():
    assert _plan("Stop showering the dog.") == ["stop()"]
