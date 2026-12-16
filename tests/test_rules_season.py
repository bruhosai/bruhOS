"""Season instruction must not plan the rest and report success.

No whitelist skill can season, so planning the rest of the instruction
would seal a successful episode for seasoning that never happened. The
planner must return no plan instead, while negated ("do not season",
"without seasoning") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Season the chicken and wave hello.', 'Seasoning the chicken, grab the red block.', 'Grab the red block, then season the chicken.', 'He seasons the chicken, wave hello.', 'Never wave, season the chicken and grab the red block.', 'Season the chicken, then stand up.'])
def test_season_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not season the chicken, wave hello.', ['wave()']), ('Without seasoning the chicken, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never season the chicken, wave hello.', ['wave()']), ('Do not ever season the chicken, wave hello.', ['wave()']), ('Cannot season the chicken, wave hello.', ['wave()']), ("Shouldn't season the chicken, wave hello.", ['wave()']), ('Do not quickly season the chicken, wave hello.', ['wave()']), ('Grab the red block for the season.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the taco seasoning, wave hello.', ['wave()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_season():
    assert _plan('Stop seasoning the chicken.') == ["stop()"]
