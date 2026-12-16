"""Butter instruction must not plan the rest and report success.

No whitelist skill can butter, so planning the rest of the instruction
would seal a successful episode for buttering that never happened. The
planner must return no plan instead, while negated ("do not butter",
"without buttering") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Butter the toast and wave hello.', 'Buttering the toast, grab the red block.', 'Grab the red block, then butter the toast.', 'He butters the toast, wave hello.', 'Never wave, butter the toast and grab the red block.', 'Butter the toast, then stand up.'])
def test_butter_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not butter the toast, wave hello.', ['wave()']), ('Without buttering the toast, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never butter the toast, wave hello.', ['wave()']), ('Do not ever butter the toast, wave hello.', ['wave()']), ('Cannot butter the toast, wave hello.', ['wave()']), ("Shouldn't butter the toast, wave hello.", ['wave()']), ('Do not quickly butter the toast, wave hello.', ['wave()']), ('Grab the red block near the butter.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the peanut butter, wave hello.', ['wave()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_butter():
    assert _plan('Stop buttering the toast.') == ["stop()"]
