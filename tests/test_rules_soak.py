"""Soak instruction must not plan the rest and report success.

No whitelist skill can soak, so planning the rest of the instruction
would seal a successful episode for soaking that never happened. The
planner must return no plan instead, while negated ("do not soak",
"without soaking") uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Soak the shirt and wave hello.', 'Soaking the shirt, grab the red block.', 'Grab the red block, then soak the shirt.', 'He soaks the shirt, wave hello.', 'Never wave, soak the shirt and grab the red block.', 'Soak the shirt, then stand up.'])
def test_soak_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not soak the shirt, wave hello.', ['wave()']), ('Without soaking the shirt, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never soak the shirt, wave hello.', ['wave()']), ('Do not ever soak the shirt, wave hello.', ['wave()']), ('Cannot soak the shirt, wave hello.', ['wave()']), ("Shouldn't soak the shirt, wave hello.", ['wave()']), ('Do not quickly soak the shirt, wave hello.', ['wave()']), ('Grab the soaked red block.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_soak():
    assert _plan('Stop soaking the shirt.') == ["stop()"]
