"""Gulp instruction must not plan the rest and report success.

No whitelist skill can gulp, so planning the rest of the instruction
would seal a successful episode for gulping that never happened. The
planner must return no plan instead, while negated ("do not gulp",
"without gulping", coordinated "do not grab or gulp"), noun/adjective
uses -- including modified and compound ones ("the red shiny new
gulp bin", "my red gulp bin", "the freshly gulped red block") --
and passive descriptions ("the red block that was gulped", "was freshly
gulped") plan exactly as before, and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Gulp the water and wave hello.', 'Gulping the water, grab the red block.', 'Grab the red block, then gulp the water.', 'He gulps the water, wave hello.', 'Never wave, gulp the water and grab the red block.', 'Gulp the water, then stand up.'])
def test_gulp_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not gulp the water, wave hello.', ['wave()']), ('Without gulping the water, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never gulp the water, wave hello.', ['wave()']), ('Do not ever gulp the water, wave hello.', ['wave()']), ('Cannot gulp the water, wave hello.', ['wave()']), ("Shouldn't gulp the water, wave hello.", ['wave()']), ('Do not quickly gulp the water, wave hello.', ['wave()']), ('Grab the red block near the gulp bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red gulp bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly gulped red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new gulp bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red gulp bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was gulped.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly gulped.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or gulp the water, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_gulp():
    assert _plan('Stop gulping the water.') == ['stop()']
