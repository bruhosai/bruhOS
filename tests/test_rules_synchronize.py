"""Synchronize instruction must not plan the rest and report success.

No whitelist skill can synchronize, so planning the rest of the instruction
would seal a successful episode for synchronizing that never happened. The
planner must return no plan instead, while negated ("do not synchronize",
"without synchronizing") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Synchronize the files and wave hello.', 'Synchronizing the files, grab the red block.', 'Grab the red block, then synchronize the files.', 'He synchronizes the files, wave hello.', 'Never wave, synchronize the files and grab the red block.', 'Synchronize the files, then stand up.', 'After you synchronized the files, wave hello.'])
def test_synchronize_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not synchronize the files, wave hello.', ['wave()']), ('Without synchronizing the files, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never synchronize the files, wave hello.', ['wave()']), ('Do not ever synchronize the files, wave hello.', ['wave()']), ('Cannot synchronize the files, wave hello.', ['wave()']), ("Shouldn't synchronize the files, wave hello.", ['wave()']), ('Do not quickly synchronize the files, wave hello.', ['wave()']), ('Grab the synchronized red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the synchronize.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_synchronize():
    assert _plan("Stop synchronizing the files.") == ["stop()"]
