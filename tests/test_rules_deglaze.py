"""Deglaze instruction must not plan the rest and report success.

No whitelist skill can deglaze, so planning the rest of the instruction
would seal a successful episode for deglazing that never happened. The
planner must return no plan instead, while negated ("do not deglaze",
"without deglazing") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Deglaze the pan and wave hello.', 'Deglazing the pan, grab the red block.', 'Grab the red block, then deglaze the pan.', 'He deglazes the pan, wave hello.', 'Never wave, deglaze the pan and grab the red block.', 'Deglaze the pan, then stand up.', 'After you deglazed the pan, wave hello.'])
def test_deglaze_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not deglaze the pan, wave hello.', ['wave()']), ('Without deglazing the pan, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never deglaze the pan, wave hello.', ['wave()']), ('Do not ever deglaze the pan, wave hello.', ['wave()']), ('Cannot deglaze the pan, wave hello.', ['wave()']), ("Shouldn't deglaze the pan, wave hello.", ['wave()']), ('Do not quickly deglaze the pan, wave hello.', ['wave()']), ('Grab the deglaze red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the deglazed red block.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_deglaze():
    assert _plan("Stop deglazing the pan.") == ["stop()"]
