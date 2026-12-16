"""Bridle instruction must not plan the rest and report success.

No whitelist skill can bridle, so planning the rest of the instruction
would seal a successful episode for bridling that never happened. The
planner must return no plan instead, while negated ("do not bridle",
"without bridling", coordinated "do not grab or bridle"), noun/adjective
uses -- including modified and compound ones ("the red shiny new
bridle bin", "my red bridle bin", "the freshly bridled red block") --
and passive descriptions ("the red block that was bridled", "was freshly
bridled") plan exactly as before, and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Bridle the horse and wave hello.', 'Bridling the horse, grab the red block.', 'Grab the red block, then bridle the horse.', 'He bridles the horse, wave hello.', 'Never wave, bridle the horse and grab the red block.', 'Bridle the horse, then stand up.'])
def test_bridle_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not bridle the horse, wave hello.', ['wave()']), ('Without bridling the horse, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never bridle the horse, wave hello.', ['wave()']), ('Do not ever bridle the horse, wave hello.', ['wave()']), ('Cannot bridle the horse, wave hello.', ['wave()']), ("Shouldn't bridle the horse, wave hello.", ['wave()']), ('Do not quickly bridle the horse, wave hello.', ['wave()']), ('Grab the red block near the bridle bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red bridle bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly bridled red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bridle bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red bridle bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was bridled.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly bridled.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or bridle the horse, stand up.', ['stand_up()']), ('Grab the red block that gets bridled.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab the big red block or bridle the thing, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_bridle():
    assert _plan('Stop bridling the horse.') == ['stop()']
