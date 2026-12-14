"""Brine instruction must not plan the rest and report success.

No whitelist skill can brine, so planning the rest of the instruction
would seal a successful episode for brining that never happened. The
planner must return no plan instead, while negated ("do not brine",
"without brining") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Brine the turkey and wave hello.', 'Brining the turkey, grab the red block.', 'Grab the red block, then brine the turkey.', 'He brines the turkey, wave hello.', 'Never wave, brine the turkey and grab the red block.', 'Brine the turkey, then stand up.', 'After you brined the turkey, wave hello.'])
def test_brine_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not brine the turkey, wave hello.', ['wave()']), ('Without brining the turkey, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never brine the turkey, wave hello.', ['wave()']), ('Do not ever brine the turkey, wave hello.', ['wave()']), ('Cannot brine the turkey, wave hello.', ['wave()']), ("Shouldn't brine the turkey, wave hello.", ['wave()']), ('Do not quickly brine the turkey, wave hello.', ['wave()']), ('Grab the brine red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the brined red block.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_brine():
    assert _plan("Stop brining the turkey.") == ["stop()"]
