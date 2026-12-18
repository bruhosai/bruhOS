"""Collateralize instruction must not plan the rest and report success.

No whitelist skill can collateralize, so planning the rest of the instruction
would seal a successful episode for collateralizing that never happened. The
planner must return no plan instead, while negated ("do not collateralize",
"without collateralizing") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Collateralize the debt and wave hello.', 'Collateralizing the debt, grab the red block.', 'Grab the red block, then collateralize the debt.', 'He collateralizes the debt, wave hello.', 'Never wave, collateralize the debt and grab the red block.', 'Collateralize the debt, then stand up.', 'After you collateralized the debt, wave hello.'])
def test_collateralize_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not collateralize the debt, wave hello.', ['wave()']), ('Without collateralizing the debt, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never collateralize the debt, wave hello.', ['wave()']), ('Do not ever collateralize the debt, wave hello.', ['wave()']), ('Cannot collateralize the debt, wave hello.', ['wave()']), ("Shouldn't collateralize the debt, wave hello.", ['wave()']), ('Do not quickly collateralize the debt, wave hello.', ['wave()']), ('Grab the collateralized red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the collateralize.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_collateralize():
    assert _plan("Stop collateralizing the debt.") == ["stop()"]
