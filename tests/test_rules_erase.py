"""Erase instruction must not plan the rest and report success.

No whitelist skill can erase, so planning the rest of the instruction
would seal a successful episode for erasing that never happened. The
planner must return no plan instead, while negated ("do not erase",
"without erasing") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Erase the board and wave hello.', 'Erasing the board, grab the red block.', 'Grab the red block, then erase the board.', 'He erases the board, wave hello.', 'Never wave, erase the board and grab the red block.', 'Erase the board, then stand up.'])
def test_erase_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not erase the board, wave hello.', ['wave()']), ('Without erasing the board, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never erase the board, wave hello.', ['wave()']), ('Do not ever erase the board, wave hello.', ['wave()']), ('Cannot erase the board, wave hello.', ['wave()']), ("Shouldn't erase the board, wave hello.", ['wave()']), ('Do not quickly erase the board, wave hello.', ['wave()']), ('Grab the red block near the erase bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly erased red block.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_erase():
    assert _plan('Stop erasing the board.') == ["stop()"]
