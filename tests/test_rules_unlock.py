"""A unlock instruction must not plan the rest and report success.

No whitelist skill can unlock, so planning the rest of the instruction
would seal a successful episode for unlocking that never happened. The
planner must return no plan instead, while negated ("do not unlock",
"without unlocking") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", [
    'Unlock the door and wave hello.',
    'Unlocking the door, grab the red block.',
    'Grab the red block, then unlock the door.',
    'He unlocks the door, wave hello.',
    'Never wave, unlock the door and grab the red block.',
    'Unlock the door, then stand up.',
])
def test_unlock_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [
    ('Wave hello.', ['wave()']),
    ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']),
    ('Do not unlock the door, wave hello.', ['wave()']),
    ('Without unlocking the door, grab the red block.', ['walk_toward(target=red_block)', 'grab()']),
    ('Never unlock the door, wave hello.', ['wave()']),
    ('Do not ever unlock the door, wave hello.', ['wave()']),
    ('Cannot unlock the door, wave hello.', ['wave()']),
    ("Shouldn't unlock the door, wave hello.", ['wave()']),
    ('Do not quickly unlock the door, wave hello.', ['wave()']),
    ('Grab the red block next to the unlocked door.', ['walk_toward(target=red_block)', 'grab()']),
    ('Wave hello, the door is unlocked.', ['wave()']),
    ('Wave hello, the door is already unlocked.', ['wave()']),
    ('Grab the red block next to that unlocked door.', ['walk_toward(target=red_block)', 'grab()']),
])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_unlock():
    assert _plan('Stop unlocking the door.') == ["stop()"]
