"""Securitize instruction must not plan the rest and report success.

No whitelist skill can securitize, so planning the rest of the instruction
would seal a successful episode for securitizing that never happened. The
planner must return no plan instead, while negated ("do not securitize",
"without securitizing") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Securitize the loan and wave hello.', 'Securitizing the loan, grab the red block.', 'Grab the red block, then securitize the loan.', 'He securitizes the loan, wave hello.', 'Never wave, securitize the loan and grab the red block.', 'Securitize the loan, then stand up.', 'After you securitized the loan, wave hello.'])
def test_securitize_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not securitize the loan, wave hello.', ['wave()']), ('Without securitizing the loan, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never securitize the loan, wave hello.', ['wave()']), ('Do not ever securitize the loan, wave hello.', ['wave()']), ('Cannot securitize the loan, wave hello.', ['wave()']), ("Shouldn't securitize the loan, wave hello.", ['wave()']), ('Do not quickly securitize the loan, wave hello.', ['wave()']), ('Grab the securitized red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the securitize.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_securitize():
    assert _plan("Stop securitizing the loan.") == ["stop()"]
