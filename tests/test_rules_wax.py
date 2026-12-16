"""Wax instruction must not plan the rest and report success.

No whitelist skill can wax, so planning the rest of the instruction
would seal a successful episode for waxing that never happened. The
planner must return no plan instead, while negated ("do not wax",
"without waxing") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Wax the floor and wave hello.', 'Waxing the floor, grab the red block.', 'Grab the red block, then wax the floor.', 'He waxes the floor, wave hello.', 'Never wave, wax the floor and grab the red block.', 'Wax the floor, then stand up.'])
def test_wax_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not wax the floor, wave hello.', ['wave()']), ('Without waxing the floor, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never wax the floor, wave hello.', ['wave()']), ('Do not ever wax the floor, wave hello.', ['wave()']), ('Cannot wax the floor, wave hello.', ['wave()']), ("Shouldn't wax the floor, wave hello.", ['wave()']), ('Do not quickly wax the floor, wave hello.', ['wave()']), ('Grab the wax red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the candle wax red block.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_wax():
    assert _plan('Stop waxing the floor.') == ["stop()"]
