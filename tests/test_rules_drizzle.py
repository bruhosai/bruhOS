"""Drizzle instruction must not plan the rest and report success.

No whitelist skill can drizzle, so planning the rest of the instruction
would seal a successful episode for drizzling that never happened. The
planner must return no plan instead, while negated ("do not drizzle",
"without drizzling") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Drizzle the sauce and wave hello.', 'Drizzling the sauce, grab the red block.', 'Grab the red block, then drizzle the sauce.', 'He drizzles the sauce, wave hello.', 'Never wave, drizzle the sauce and grab the red block.', 'Drizzle the sauce, then stand up.'])
def test_drizzle_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not drizzle the sauce, wave hello.', ['wave()']), ('Without drizzling the sauce, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never drizzle the sauce, wave hello.', ['wave()']), ('Do not ever drizzle the sauce, wave hello.', ['wave()']), ('Cannot drizzle the sauce, wave hello.', ['wave()']), ("Shouldn't drizzle the sauce, wave hello.", ['wave()']), ('Do not quickly drizzle the sauce, wave hello.', ['wave()']), ('Grab the red block near the drizzle.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the lemon drizzle cake, wave hello.', ['wave()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_drizzle():
    assert _plan('Stop drizzling the sauce.') == ["stop()"]
