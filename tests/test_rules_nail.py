"""Nail instruction must not plan the rest and report success.

No whitelist skill can nail, so planning the rest of the instruction
would seal a successful episode for nailing that never happened. The
planner must return no plan instead, while negated ("do not nail",
"without nailing") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Nail the board and wave hello.', 'Nailing the board, grab the red block.', 'Grab the red block, then nail the board.', 'He nails the board, wave hello.', 'Never wave, nail the board and grab the red block.', 'Nail the board, then stand up.'])
def test_nail_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not nail the board, wave hello.', ['wave()']), ('Without nailing the board, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never nail the board, wave hello.', ['wave()']), ('Do not ever nail the board, wave hello.', ['wave()']), ('Cannot nail the board, wave hello.', ['wave()']), ("Shouldn't nail the board, wave hello.", ['wave()']), ('Do not quickly nail the board, wave hello.', ['wave()']), ('Grab the nail red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the rusty nail red block.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_nail():
    assert _plan('Stop nailing the board.') == ["stop()"]
