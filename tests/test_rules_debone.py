"""Debone instruction must not plan the rest and report success.

No whitelist skill can debone, so planning the rest of the instruction
would seal a successful episode for deboning that never happened. The
planner must return no plan instead, while negated ("do not debone",
"without deboning") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Debone the chicken and wave hello.', 'Deboning the chicken, grab the red block.', 'Grab the red block, then debone the chicken.', 'He debones the chicken, wave hello.', 'Never wave, debone the chicken and grab the red block.', 'Debone the chicken, then stand up.'])
def test_debone_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not debone the chicken, wave hello.', ['wave()']), ('Without deboning the chicken, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never debone the chicken, wave hello.', ['wave()']), ('Do not ever debone the chicken, wave hello.', ['wave()']), ('Cannot debone the chicken, wave hello.', ['wave()']), ("Shouldn't debone the chicken, wave hello.", ['wave()']), ('Do not quickly debone the chicken, wave hello.', ['wave()']), ('Grab the red block near the debone bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly deboned red block.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_debone():
    assert _plan('Stop deboning the chicken.') == ["stop()"]
