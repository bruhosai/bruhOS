"""A pet instruction must not plan the rest and report success.

No whitelist skill can pet, so planning the rest of the instruction
would seal a successful episode for petting that never happened. The
planner must return no plan instead, while negated ("do not pet",
"without petting") and noun ("the pet") uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", [
    'Pet the dog and wave hello.',
    'Petting the dog, grab the red block.',
    'Grab the red block, then pet the dog.',
    'He pets the dog, wave hello.',
    'Never wave, pet the dog and grab the red block.',
    'Pet the dog, then stand up.',
])
def test_pet_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [
    ('Wave hello.', ['wave()']),
    ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']),
    ('Do not pet the dog, wave hello.', ['wave()']),
    ('Without petting the dog, grab the red block.', ['walk_toward(target=red_block)', 'grab()']),
    ('Never pet the dog, wave hello.', ['wave()']),
    ('Do not ever pet the dog, wave hello.', ['wave()']),
    ('Cannot pet the dog, wave hello.', ['wave()']),
    ("Shouldn't pet the dog, wave hello.", ['wave()']),
    ('Do not quickly pet the dog, wave hello.', ['wave()']),
    ('Wave hello at the petting zoo.', ['wave()']),
    ('Wave hello to the pet.', ['wave()']),
])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_pet():
    assert _plan("Stop petting the dog.") == ["stop()"]
