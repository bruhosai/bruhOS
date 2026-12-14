"""Spread instruction must not plan the rest and report success.

No whitelist skill can spread, so planning the rest of the instruction
would seal a successful episode for spreading that never happened. The
planner must return no plan instead, while negated ("do not spread",
"without spreading") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Spread the butter and wave hello.', 'Spreading the butter, grab the red block.', 'Grab the red block, then spread the butter.', 'He spreads the butter, wave hello.', 'Never wave, spread the butter and grab the red block.', 'Spread the butter, then stand up.', 'After you spread the butter, wave hello.'])
def test_spread_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not spread the butter, wave hello.', ['wave()']), ('Without spreading the butter, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never spread the butter, wave hello.', ['wave()']), ('Do not ever spread the butter, wave hello.', ['wave()']), ('Cannot spread the butter, wave hello.', ['wave()']), ("Shouldn't spread the butter, wave hello.", ['wave()']), ('Do not quickly spread the butter, wave hello.', ['wave()']), ('Grab the spread red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the spread red block.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_spread():
    assert _plan("Stop spreading the butter.") == ["stop()"]
