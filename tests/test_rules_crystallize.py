"""Crystallize instruction must not plan the rest and report success.

No whitelist skill can crystallize, so planning the rest of the instruction
would seal a successful episode for crystallizing that never happened. The
planner must return no plan instead, while negated ("do not crystallize",
"without crystallizing") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Crystallize the solution and wave hello.', 'Crystallizing the solution, grab the red block.', 'Grab the red block, then crystallize the solution.', 'He crystallizes the solution, wave hello.', 'Never wave, crystallize the solution and grab the red block.', 'Crystallize the solution, then stand up.', 'After you crystallized the solution, wave hello.'])
def test_crystallize_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not crystallize the solution, wave hello.', ['wave()']), ('Without crystallizing the solution, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never crystallize the solution, wave hello.', ['wave()']), ('Do not ever crystallize the solution, wave hello.', ['wave()']), ('Cannot crystallize the solution, wave hello.', ['wave()']), ("Shouldn't crystallize the solution, wave hello.", ['wave()']), ('Do not quickly crystallize the solution, wave hello.', ['wave()']), ('Grab the crystallized red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the crystallize.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_crystallize():
    assert _plan("Stop crystallizing the solution.") == ["stop()"]
