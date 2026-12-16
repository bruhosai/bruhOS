"""A hammer instruction must not plan the rest and report success.

No whitelist skill can hammer, so planning the rest of the instruction
would seal a successful episode for hammering that never happened. The
planner must return no plan instead, while negated ("do not hammer",
"without hammering") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", [
    'Hammer the nail and wave hello.',
    'Hammering the nail, grab the red block.',
    'Grab the red block, then hammer the nail.',
    'He hammers the nail, wave hello.',
    'Never wave, hammer the nail and grab the red block.',
    'Hammer the nail, then stand up.',
])
def test_hammer_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [
    ('Wave hello.', ['wave()']),
    ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']),
    ('Do not hammer the nail, wave hello.', ['wave()']),
    ('Without hammering the nail, grab the red block.', ['walk_toward(target=red_block)', 'grab()']),
    ('Never hammer the nail, wave hello.', ['wave()']),
    ('Do not ever hammer the nail, wave hello.', ['wave()']),
    ('Cannot hammer the nail, wave hello.', ['wave()']),
    ("Shouldn't hammer the nail, wave hello.", ['wave()']),
    ('Do not quickly hammer the nail, wave hello.', ['wave()']),
    ('Grab the red block next to a hammer.', ['walk_toward(target=red_block)', 'grab()']),
    ('Wave hello next to the hammer.', ['wave()']),
    ('Wave hello near claw hammer.', ['wave()']),
])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_hammer():
    assert _plan('Stop hammering the nail.') == ["stop()"]
