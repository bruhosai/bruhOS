"""A roast instruction must not plan the rest and report success.

No whitelist skill can roast, so planning the rest of the instruction
would seal a successful episode for roasting that never happened. The
planner must return no plan instead, while negated ("do not roast",
"without roasting") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", [
    'Roast the chicken and wave hello.',
    'Roasting the chicken, grab the red block.',
    'Grab the red block, then roast the chicken.',
    'He roasts the chicken, wave hello.',
    'Never wave, roast the chicken and grab the red block.',
    'Roast the chicken, then stand up.',
])
def test_roast_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [
    ('Wave hello.', ['wave()']),
    ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']),
    ('Do not roast the chicken, wave hello.', ['wave()']),
    ('Without roasting the chicken, grab the red block.', ['walk_toward(target=red_block)', 'grab()']),
    ('Never roast the chicken, wave hello.', ['wave()']),
    ('Do not ever roast the chicken, wave hello.', ['wave()']),
    ('Cannot roast the chicken, wave hello.', ['wave()']),
    ("Shouldn't roast the chicken, wave hello.", ['wave()']),
    ('Do not quickly roast the chicken, wave hello.', ['wave()']),
    ('Grab the red block next to a roast.', ['walk_toward(target=red_block)', 'grab()']),
    ('Wave hello next to the roast dinner.', ['wave()']),
    ('Wave hello near roasted peanuts.', ['wave()']),
])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_roast():
    assert _plan('Stop roasting the chicken.') == ["stop()"]
