"""Locksmith instruction must not plan the rest and report success.

No whitelist skill can locksmith, so planning the rest of the instruction
would seal a successful episode for locksmithing that never happened. The
planner must return no plan instead, while negated ("do not locksmith",
"without locksmithing") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Locksmith the door and wave hello.', 'Locksmithing the door, grab the red block.', 'Grab the red block, then locksmith the door.', 'He locksmiths the door, wave hello.', 'Never wave, locksmith the door and grab the red block.', 'Locksmith the door, then stand up.', 'After you locksmithed the door, wave hello.'])
def test_locksmith_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not locksmith the door, wave hello.', ['wave()']), ('Without locksmithing the door, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never locksmith the door, wave hello.', ['wave()']), ('Do not ever locksmith the door, wave hello.', ['wave()']), ('Cannot locksmith the door, wave hello.', ['wave()']), ("Shouldn't locksmith the door, wave hello.", ['wave()']), ('Do not quickly locksmith the door, wave hello.', ['wave()']), ('Grab the locksmithed red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the locksmithed door.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_locksmith():
    assert _plan("Stop locksmithing the door.") == ["stop()"]
