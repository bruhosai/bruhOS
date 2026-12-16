"""A groom instruction must not plan the rest and report success.

No whitelist skill can groom, so planning the rest of the instruction
would seal a successful episode for grooming that never happened. The
planner must return no plan instead, while negated ("do not groom",
"without grooming") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Groom the dog and wave hello.', 'Grooming the dog, grab the red block.', 'Grab the red block, then groom the dog.', 'He grooms the dog, wave hello.', 'Never wave, groom the dog and grab the red block.', 'Groom the dog, then stand up.'])
def test_groom_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not groom the dog, wave hello.', ['wave()']), ('Without grooming the dog, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never groom the dog, wave hello.', ['wave()']), ('Do not ever groom the dog, wave hello.', ['wave()']), ('Cannot groom the dog, wave hello.', ['wave()']), ("Shouldn't groom the dog, wave hello.", ['wave()']), ('Do not quickly groom the dog, wave hello.', ['wave()']), ('Wave hello next to a groom.', ['wave()']), ('Do not wave or groom the dog, grab the red block.', ['wave()']), ('Do not jump or groom the dog, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Without waving or grooming the dog, grab the red block.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_groom():
    assert _plan('Stop grooming the dog.') == ["stop()"]
