"""Dilute instruction must not plan the rest and report success.

No whitelist skill can dilute, so planning the rest of the instruction
would seal a successful episode for diluting that never happened. The
planner must return no plan instead, while negated ("do not dilute",
"without diluting") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Dilute the solution and wave hello.', 'Diluting the solution, grab the red block.', 'Grab the red block, then dilute the solution.', 'He dilutes the solution, wave hello.', 'Never wave, dilute the solution and grab the red block.', 'Dilute the solution, then stand up.'])
def test_dilute_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not dilute the solution, wave hello.', ['wave()']), ('Without diluting the solution, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never dilute the solution, wave hello.', ['wave()']), ('Do not ever dilute the solution, wave hello.', ['wave()']), ('Cannot dilute the solution, wave hello.', ['wave()']), ("Shouldn't dilute the solution, wave hello.", ['wave()']), ('Do not quickly dilute the solution, wave hello.', ['wave()']), ('Grab the red block near the dilute bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red dilute bin.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_dilute():
    assert _plan('Stop diluting the solution.') == ["stop()"]
