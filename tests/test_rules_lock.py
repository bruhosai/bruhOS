"""A lock instruction must not plan the rest and report success.

No whitelist skill can lock, so planning the rest of the instruction
would seal a successful episode for locking that never happened. The
planner must return no plan instead, while negated ("do not lock",
"without locking") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", [
    'Lock the door and wave hello.',
    'Locking the door, grab the red block.',
    'Grab the red block, then lock the door.',
    'He locks the door, wave hello.',
    'Never wave, lock the door and grab the red block.',
    'Lock the door, then stand up.',
])
def test_lock_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [
    ('Wave hello.', ['wave()']),
    ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']),
    ('Do not lock the door, wave hello.', ['wave()']),
    ('Without locking the door, grab the red block.', ['walk_toward(target=red_block)', 'grab()']),
    ('Never lock the door, wave hello.', ['wave()']),
    ('Do not ever lock the door, wave hello.', ['wave()']),
    ('Cannot lock the door, wave hello.', ['wave()']),
    ("Shouldn't lock the door, wave hello.", ['wave()']),
    ('Do not quickly lock the door, wave hello.', ['wave()']),
    ('Grab the red block next to a lock.', ['walk_toward(target=red_block)', 'grab()']),
    ('Wave hello next to the lock screen.', ['wave()']),
    ('Wave hello near door lock.', ['wave()']),
])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_lock():
    assert _plan('Stop locking the door.') == ["stop()"]
