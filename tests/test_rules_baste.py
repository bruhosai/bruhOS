"""Baste instruction must not plan the rest and report success.

No whitelist skill can baste, so planning the rest of the instruction
would seal a successful episode for basting that never happened. The
planner must return no plan instead, while negated ("do not baste",
"without basting") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Baste the turkey and wave hello.', 'Basting the turkey, grab the red block.', 'Grab the red block, then baste the turkey.', 'He bastes the turkey, wave hello.', 'Never wave, baste the turkey and grab the red block.', 'Baste the turkey, then stand up.'])
def test_baste_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not baste the turkey, wave hello.', ['wave()']), ('Without basting the turkey, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never baste the turkey, wave hello.', ['wave()']), ('Do not ever baste the turkey, wave hello.', ['wave()']), ('Cannot baste the turkey, wave hello.', ['wave()']), ("Shouldn't baste the turkey, wave hello.", ['wave()']), ('Do not quickly baste the turkey, wave hello.', ['wave()']), ('Do not please baste the turkey, wave hello.', ['wave()']), ('Grab the basting brush, wave hello.', ['wave()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_baste():
    assert _plan('Stop basting the turkey.') == ["stop()"]
