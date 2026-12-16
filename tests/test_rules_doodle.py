"""Doodle instruction must not plan the rest and report success.

No whitelist skill can doodle, so planning the rest of the instruction
would seal a successful episode for doodling that never happened. The
planner must return no plan instead, while negated ("do not doodle",
"without doodling", coordinated "do not grab or doodle"), noun/adjective
uses -- including modified and compound ones ("the red shiny new
doodle bin", "my red doodle bin", "the freshly doodled red block") --
and passive descriptions ("the red block that was doodled", "was freshly
doodled") plan exactly as before, and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Doodle the picture and wave hello.', 'Doodling the picture, grab the red block.', 'Grab the red block, then doodle the picture.', 'He doodles the picture, wave hello.', 'Never wave, doodle the picture and grab the red block.', 'Doodle the picture, then stand up.'])
def test_doodle_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not doodle the picture, wave hello.', ['wave()']), ('Without doodling the picture, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never doodle the picture, wave hello.', ['wave()']), ('Do not ever doodle the picture, wave hello.', ['wave()']), ('Cannot doodle the picture, wave hello.', ['wave()']), ("Shouldn't doodle the picture, wave hello.", ['wave()']), ('Do not quickly doodle the picture, wave hello.', ['wave()']), ('Grab the red block near the doodle bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red doodle bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly doodled red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new doodle bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red doodle bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was doodled.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly doodled.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or doodle the picture, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_doodle():
    assert _plan('Stop doodling the picture.') == ['stop()']


def test_doodle_not_only_is_an_instruction():
    assert _plan('Not only Doodle the cabinet, also wave hello.') == []


def test_doodle_four_modifier_noun_now_and_gets_passive_controls():
    assert _plan('Grab the red block near the big red shiny new doodle bin.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that is now doodled.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that gets doodled.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Do not grab the big red block or doodle the thing, stand up.') == ['stand_up()']
