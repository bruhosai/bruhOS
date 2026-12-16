"""Marinate instruction must not plan the rest and report success.

No whitelist skill can marinate, so planning the rest of the instruction
would seal a successful episode for marinating that never happened. The
planner must return no plan instead, while negated ("do not marinate",
"without marinating") uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Marinate the chicken and wave hello.', 'Marinating the chicken, grab the red block.', 'Grab the red block, then marinate the chicken.', 'He marinates the chicken, wave hello.', 'Never wave, marinate the chicken and grab the red block.', 'Marinate the chicken, then stand up.'])
def test_marinate_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not marinate the chicken, wave hello.', ['wave()']), ('Without marinating the chicken, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never marinate the chicken, wave hello.', ['wave()']), ('Do not ever marinate the chicken, wave hello.', ['wave()']), ('Cannot marinate the chicken, wave hello.', ['wave()']), ("Shouldn't marinate the chicken, wave hello.", ['wave()']), ('Do not quickly marinate the chicken, wave hello.', ['wave()']), ('Grab the marinated red block.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_marinate():
    assert _plan('Stop marinating the chicken.') == ["stop()"]
