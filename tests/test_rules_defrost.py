"""Defrost instruction must not plan the rest and report success.

No whitelist skill can defrost, so planning the rest of the instruction
would seal a successful episode for defrosting that never happened. The
planner must return no plan instead, while negated ("do not defrost",
"without defrosting") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Defrost the chicken and wave hello.', 'Defrosting the chicken, grab the red block.', 'Grab the red block, then defrost the chicken.', 'He defrosts the chicken, wave hello.', 'Never wave, defrost the chicken and grab the red block.', 'Defrost the chicken, then stand up.'])
def test_defrost_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not defrost the chicken, wave hello.', ['wave()']), ('Without defrosting the chicken, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never defrost the chicken, wave hello.', ['wave()']), ('Do not ever defrost the chicken, wave hello.', ['wave()']), ('Cannot defrost the chicken, wave hello.', ['wave()']), ("Shouldn't defrost the chicken, wave hello.", ['wave()']), ('Do not quickly defrost the chicken, wave hello.', ['wave()']), ('Grab the red block near the defrost tray.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_defrost():
    assert _plan('Stop defrosting the chicken.') == ["stop()"]
