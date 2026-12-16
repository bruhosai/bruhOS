"""Percolate instruction must not plan the rest and report success.

No whitelist skill can percolate, so planning the rest of the instruction
would seal a successful episode for percolating that never happened. The
planner must return no plan instead, while negated ("do not percolate",
"without percolating") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Percolate the coffee and wave hello.', 'Percolating the coffee, grab the red block.', 'Grab the red block, then percolate the coffee.', 'He percolates the coffee, wave hello.', 'Never wave, percolate the coffee and grab the red block.', 'Percolate the coffee, then stand up.'])
def test_percolate_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not percolate the coffee, wave hello.', ['wave()']), ('Without percolating the coffee, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never percolate the coffee, wave hello.', ['wave()']), ('Do not ever percolate the coffee, wave hello.', ['wave()']), ('Cannot percolate the coffee, wave hello.', ['wave()']), ("Shouldn't percolate the coffee, wave hello.", ['wave()']), ('Do not quickly percolate the coffee, wave hello.', ['wave()']), ('Grab the red block near the percolate bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly percolated red block.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_percolate():
    assert _plan('Stop percolating the coffee.') == ["stop()"]
