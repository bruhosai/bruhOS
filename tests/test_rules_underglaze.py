"""Underglaze instruction must not plan the rest and report success.

No whitelist skill can underglaze, so planning the rest of the instruction
would seal a successful episode for underglazing that never happened. The
planner must return no plan instead, while negated ("do not underglaze",
"without underglazing") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Underglaze the pot and wave hello.', 'Underglazing the pot, grab the red block.', 'Grab the red block, then underglaze the pot.', 'He underglazes the pot, wave hello.', 'Never wave, underglaze the pot and grab the red block.', 'Underglaze the pot, then stand up.', 'After you underglazed the pot, wave hello.'])
def test_underglaze_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not underglaze the pot, wave hello.', ['wave()']), ('Without underglazing the pot, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never underglaze the pot, wave hello.', ['wave()']), ('Do not ever underglaze the pot, wave hello.', ['wave()']), ('Cannot underglaze the pot, wave hello.', ['wave()']), ("Shouldn't underglaze the pot, wave hello.", ['wave()']), ('Do not quickly underglaze the pot, wave hello.', ['wave()']), ('Grab the underglazed red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the underglazed pot.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_underglaze():
    assert _plan("Stop underglazing the pot.") == ["stop()"]
