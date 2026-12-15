"""Braze instruction must not plan the rest and report success.

No whitelist skill can braze, so planning the rest of the instruction
would seal a successful episode for brazing that never happened. The
planner must return no plan instead, while negated ("do not braze",
"without brazing") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Braze the copper and wave hello.', 'Brazing the copper, grab the red block.', 'Grab the red block, then braze the copper.', 'He brazes the copper, wave hello.', 'Never wave, braze the copper and grab the red block.', 'Braze the copper, then stand up.', 'After you brazed the copper, wave hello.'])
def test_braze_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not braze the copper, wave hello.', ['wave()']), ('Without brazing the copper, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never braze the copper, wave hello.', ['wave()']), ('Do not ever braze the copper, wave hello.', ['wave()']), ('Cannot braze the copper, wave hello.', ['wave()']), ("Shouldn't braze the copper, wave hello.", ['wave()']), ('Do not quickly braze the copper, wave hello.', ['wave()']), ('Grab the brazed red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the braze.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_braze():
    assert _plan("Stop brazing the copper.") == ["stop()"]
