"""Shampoo instruction must not plan the rest and report success.

No whitelist skill can shampoo, so planning the rest of the instruction
would seal a successful episode for shampooing that never happened. The
planner must return no plan instead, while negated ("do not shampoo",
"without shampooing", coordinated "do not grab or shampoo"), noun/adjective
uses -- including modified and compound ones ("the red shiny new
shampoo bin", "my red shampoo bin", "the freshly shampooed red block") --
and passive descriptions ("the red block that was shampooed", "was freshly
shampooed") plan exactly as before, and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Shampoo the dog and wave hello.', 'Shampooing the dog, grab the red block.', 'Grab the red block, then shampoo the dog.', 'He shampoos the dog, wave hello.', 'Never wave, shampoo the dog and grab the red block.', 'Shampoo the dog, then stand up.'])
def test_shampoo_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not shampoo the dog, wave hello.', ['wave()']), ('Without shampooing the dog, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never shampoo the dog, wave hello.', ['wave()']), ('Do not ever shampoo the dog, wave hello.', ['wave()']), ('Cannot shampoo the dog, wave hello.', ['wave()']), ("Shouldn't shampoo the dog, wave hello.", ['wave()']), ('Do not quickly shampoo the dog, wave hello.', ['wave()']), ('Grab the red block near the shampoo bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shampoo bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly shampooed red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new shampoo bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red shampoo bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was shampooed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly shampooed.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or shampoo the dog, stand up.', ['stand_up()']), ('Grab the red block that gets shampooed.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab the big red block or shampoo the thing, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_shampoo():
    assert _plan('Stop shampooing the dog.') == ['stop()']
