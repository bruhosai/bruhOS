"""Churn instruction must not plan the rest and report success.

No whitelist skill can churn, so planning the rest of the instruction
would seal a successful episode for churning that never happened. The
planner must return no plan instead, while negated ("do not churn",
"without churning") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Churn the butter and wave hello.', 'Churning the butter, grab the red block.', 'Grab the red block, then churn the butter.', 'He churns the butter, wave hello.', 'Never wave, churn the butter and grab the red block.', 'Churn the butter, then stand up.'])
def test_churn_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not churn the butter, wave hello.', ['wave()']), ('Without churning the butter, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never churn the butter, wave hello.', ['wave()']), ('Do not ever churn the butter, wave hello.', ['wave()']), ('Cannot churn the butter, wave hello.', ['wave()']), ("Shouldn't churn the butter, wave hello.", ['wave()']), ('Do not quickly churn the butter, wave hello.', ['wave()']), ('Grab the red block near the churn bin.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_churn():
    assert _plan('Stop churning the butter.') == ["stop()"]
