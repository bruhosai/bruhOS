"""Saw instruction must not plan the rest and report success.

No whitelist skill can saw, so planning the rest of the instruction
would seal a successful episode for sawing that never happened. The
planner must return no plan instead, while negated ("do not saw",
"without sawing") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Saw the board and wave hello.', 'Sawing the board, grab the red block.', 'Grab the red block, then saw the board.', 'He saws the board, wave hello.', 'Never wave, saw the board and grab the red block.', 'Saw the board, then stand up.'])
def test_saw_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not saw the board, wave hello.', ['wave()']), ('Without sawing the board, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never saw the board, wave hello.', ['wave()']), ('Do not ever saw the board, wave hello.', ['wave()']), ('Cannot saw the board, wave hello.', ['wave()']), ("Shouldn't saw the board, wave hello.", ['wave()']), ('Do not quickly saw the board, wave hello.', ['wave()']), ('Grab the red block near the saw.', ['walk_toward(target=red_block)', 'grab()']), ('I saw the red block, grab it and wave hello.', ['wave()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_saw():
    assert _plan('Stop sawing the board.') == ["stop()"]
