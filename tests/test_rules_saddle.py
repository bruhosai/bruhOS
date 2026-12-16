"""Saddle instruction must not plan the rest and report success.

No whitelist skill can saddle, so planning the rest of the instruction
would seal a successful episode for saddling that never happened. The
planner must return no plan instead, while negated ("do not saddle",
"without saddling", coordinated "do not grab or saddle"), noun/adjective
uses -- including modified and compound ones ("the red shiny new
saddle bin", "my red saddle bin", "the freshly saddled red block") --
and passive descriptions ("the red block that was saddled", "was freshly
saddled") plan exactly as before, and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Saddle the horse and wave hello.', 'Saddling the horse, grab the red block.', 'Grab the red block, then saddle the horse.', 'He saddles the horse, wave hello.', 'Never wave, saddle the horse and grab the red block.', 'Saddle the horse, then stand up.'])
def test_saddle_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not saddle the horse, wave hello.', ['wave()']), ('Without saddling the horse, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never saddle the horse, wave hello.', ['wave()']), ('Do not ever saddle the horse, wave hello.', ['wave()']), ('Cannot saddle the horse, wave hello.', ['wave()']), ("Shouldn't saddle the horse, wave hello.", ['wave()']), ('Do not quickly saddle the horse, wave hello.', ['wave()']), ('Grab the red block near the saddle bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red saddle bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly saddled red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new saddle bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red saddle bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was saddled.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly saddled.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or saddle the horse, stand up.', ['stand_up()']), ('Grab the red block that gets saddled.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab the big red block or saddle the thing, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_saddle():
    assert _plan('Stop saddling the horse.') == ['stop()']
