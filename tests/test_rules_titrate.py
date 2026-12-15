"""Titrate instruction must not plan the rest and report success.

No whitelist skill can titrate, so planning the rest of the instruction
would seal a successful episode for titrating that never happened. The
planner must return no plan instead, while negated ("do not titrate",
"without titrating") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Titrate the acid and wave hello.', 'Titrating the acid, grab the red block.', 'Grab the red block, then titrate the acid.', 'He titrates the acid, wave hello.', 'Never wave, titrate the acid and grab the red block.', 'Titrate the acid, then stand up.', 'After you titrated the acid, wave hello.'])
def test_titrate_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not titrate the acid, wave hello.', ['wave()']), ('Without titrating the acid, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never titrate the acid, wave hello.', ['wave()']), ('Do not ever titrate the acid, wave hello.', ['wave()']), ('Cannot titrate the acid, wave hello.', ['wave()']), ("Shouldn't titrate the acid, wave hello.", ['wave()']), ('Do not quickly titrate the acid, wave hello.', ['wave()']), ('Grab the titrated red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the titrated acid.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_titrate():
    assert _plan("Stop titrating the acid.") == ["stop()"]
