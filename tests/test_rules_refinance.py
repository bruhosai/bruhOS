"""Refinance instruction must not plan the rest and report success.

No whitelist skill can refinance, so planning the rest of the instruction
would seal a successful episode for refinancing that never happened. The
planner must return no plan instead, while negated ("do not refinance",
"without refinancing") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Refinance the mortgage and wave hello.', 'Refinancing the mortgage, grab the red block.', 'Grab the red block, then refinance the mortgage.', 'He refinances the mortgage, wave hello.', 'Never wave, refinance the mortgage and grab the red block.', 'Refinance the mortgage, then stand up.', 'After you refinanced the mortgage, wave hello.'])
def test_refinance_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not refinance the mortgage, wave hello.', ['wave()']), ('Without refinancing the mortgage, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never refinance the mortgage, wave hello.', ['wave()']), ('Do not ever refinance the mortgage, wave hello.', ['wave()']), ('Cannot refinance the mortgage, wave hello.', ['wave()']), ("Shouldn't refinance the mortgage, wave hello.", ['wave()']), ('Do not quickly refinance the mortgage, wave hello.', ['wave()']), ('Grab the refinanced red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the refinance.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_refinance():
    assert _plan("Stop refinancing the mortgage.") == ["stop()"]
