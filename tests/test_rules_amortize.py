"""Amortize instruction must not plan the rest and report success.

No whitelist skill can amortize, so planning the rest of the instruction
would seal a successful episode for amortizing that never happened. The
planner must return no plan instead, while negated ("do not amortize",
"without amortizing") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Amortize the loan and wave hello.', 'Amortizing the loan, grab the red block.', 'Grab the red block, then amortize the loan.', 'He amortizes the loan, wave hello.', 'Never wave, amortize the loan and grab the red block.', 'Amortize the loan, then stand up.', 'After you amortized the loan, wave hello.'])
def test_amortize_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not amortize the loan, wave hello.', ['wave()']), ('Without amortizing the loan, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never amortize the loan, wave hello.', ['wave()']), ('Do not ever amortize the loan, wave hello.', ['wave()']), ('Cannot amortize the loan, wave hello.', ['wave()']), ("Shouldn't amortize the loan, wave hello.", ['wave()']), ('Do not quickly amortize the loan, wave hello.', ['wave()']), ('Grab the amortized red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the amortize.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_amortize():
    assert _plan("Stop amortizing the loan.") == ["stop()"]
