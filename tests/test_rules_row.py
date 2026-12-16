"""Row instruction must not plan the rest and report success.

No whitelist skill can row, so planning the rest of the instruction
would seal a successful episode for rowing that never happened. The
planner must return no plan instead, while negated ("do not row",
"without rowing") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Row the boat and wave hello.', 'Rowing the boat, grab the red block.', 'Grab the red block, then row the boat.', 'He rows the boat, wave hello.', 'Never wave, row the boat and grab the red block.', 'Row the boat, then stand up.'])
def test_row_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not row the boat, wave hello.', ['wave()']), ('Without rowing the boat, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never row the boat, wave hello.', ['wave()']), ('Do not ever row the boat, wave hello.', ['wave()']), ('Cannot row the boat, wave hello.', ['wave()']), ("Shouldn't row the boat, wave hello.", ['wave()']), ('Do not quickly row the boat, wave hello.', ['wave()']), ('Grab the red block near the row of blocks.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_row():
    assert _plan('Stop rowing the boat.') == ["stop()"]
