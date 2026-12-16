"""Poolish instruction must not plan the rest and report success.

No whitelist skill can poolish, so planning the rest of the instruction
would seal a successful episode for poolishing that never happened. The
planner must return no plan instead, while negated ("do not poolish",
"without poolishing") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Poolish the dough and wave hello.', 'Poolishing the dough, grab the red block.', 'Grab the red block, then poolish the dough.', 'He poolishes the dough, wave hello.', 'Never wave, poolish the dough and grab the red block.', 'Poolish the dough, then stand up.', 'After you poolished the dough, wave hello.'])
def test_poolish_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not poolish the dough, wave hello.', ['wave()']), ('Without poolishing the dough, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never poolish the dough, wave hello.', ['wave()']), ('Do not ever poolish the dough, wave hello.', ['wave()']), ('Cannot poolish the dough, wave hello.', ['wave()']), ("Shouldn't poolish the dough, wave hello.", ['wave()']), ('Do not quickly poolish the dough, wave hello.', ['wave()']), ('Grab the poolished red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the poolish.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_poolish():
    assert _plan("Stop poolishing the dough.") == ["stop()"]
