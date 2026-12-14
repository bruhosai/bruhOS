"""Shelve instruction must not plan the rest and report success.

No whitelist skill can shelve, so planning the rest of the instruction
would seal a successful episode for shelving that never happened. The
planner must return no plan instead, while negated ("do not shelve",
"without shelving") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Shelve the books and wave hello.', 'Shelveing the books, grab the red block.', 'Grab the red block, then shelve the books.', 'He shelves the books, wave hello.', 'Never wave, shelve the books and grab the red block.', 'Shelve the books, then stand up.', 'After you shelved the books, wave hello.'])
def test_shelve_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not shelve the books, wave hello.', ['wave()']), ('Without shelving the books, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never shelve the books, wave hello.', ['wave()']), ('Do not ever shelve the books, wave hello.', ['wave()']), ('Cannot shelve the books, wave hello.', ['wave()']), ("Shouldn't shelve the books, wave hello.", ['wave()']), ('Do not quickly shelve the books, wave hello.', ['wave()']), ('Grab the shelved red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the shelve.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_shelve():
    assert _plan("Stop shelving the books.") == ["stop()"]
