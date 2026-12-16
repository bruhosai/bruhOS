"""Melt instruction must not plan the rest and report success.

No whitelist skill can melt, so planning the rest of the instruction
would seal a successful episode for melting that never happened. The
planner must return no plan instead, while negated ("do not melt",
"without melting") uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Melt the butter and wave hello.', 'Melting the butter, grab the red block.', 'Grab the red block, then melt the butter.', 'He melts the butter, wave hello.', 'Never wave, melt the butter and grab the red block.', 'Melt the butter, then stand up.'])
def test_melt_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not melt the butter, wave hello.', ['wave()']), ('Without melting the butter, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never melt the butter, wave hello.', ['wave()']), ('Do not ever melt the butter, wave hello.', ['wave()']), ('Cannot melt the butter, wave hello.', ['wave()']), ("Shouldn't melt the butter, wave hello.", ['wave()']), ('Do not quickly melt the butter, wave hello.', ['wave()']), ('Grab the melted red block.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_melt():
    assert _plan('Stop melting the butter.') == ["stop()"]
