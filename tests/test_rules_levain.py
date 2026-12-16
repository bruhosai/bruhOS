"""Levain instruction must not plan the rest and report success.

No whitelist skill can levain, so planning the rest of the instruction
would seal a successful episode for levaining that never happened. The
planner must return no plan instead, while negated ("do not levain",
"without levaining") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Levain the dough and wave hello.', 'Levaining the dough, grab the red block.', 'Grab the red block, then levain the dough.', 'He levains the dough, wave hello.', 'Never wave, levain the dough and grab the red block.', 'Levain the dough, then stand up.', 'After you levained the dough, wave hello.'])
def test_levain_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not levain the dough, wave hello.', ['wave()']), ('Without levaining the dough, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never levain the dough, wave hello.', ['wave()']), ('Do not ever levain the dough, wave hello.', ['wave()']), ('Cannot levain the dough, wave hello.', ['wave()']), ("Shouldn't levain the dough, wave hello.", ['wave()']), ('Do not quickly levain the dough, wave hello.', ['wave()']), ('Grab the levained red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the levain.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_levain():
    assert _plan("Stop levaining the dough.") == ["stop()"]
