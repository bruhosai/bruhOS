"""A sand instruction must not plan the rest and report success.

No whitelist skill can sand, so planning the rest of the instruction
would seal a successful episode for sanding that never happened. The
planner must return no plan instead, while negated ("do not sand",
"without sanding") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Sand the board and wave hello.', 'Sanding the board, grab the red block.', 'Grab the red block, then sand the board.', 'He sands the board, wave hello.', 'Never wave, sand the board and grab the red block.', 'Sand the board, then stand up.'])
def test_sand_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not sand the board, wave hello.', ['wave()']), ('Without sanding the board, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never sand the board, wave hello.', ['wave()']), ('Do not ever sand the board, wave hello.', ['wave()']), ('Cannot sand the board, wave hello.', ['wave()']), ("Shouldn't sand the board, wave hello.", ['wave()']), ('Do not quickly sand the board, wave hello.', ['wave()']), ('Grab the red block next to the sand.', ['walk_toward(target=red_block)', 'grab()']), ('Grab some sand paper and wave hello.', ['wave()']), ('Do not jump or sand the board, grab the red block.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_sand():
    assert _plan('Stop sanding the board.') == ["stop()"]
