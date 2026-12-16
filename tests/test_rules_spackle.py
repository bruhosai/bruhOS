"""Spackle instruction must not plan the rest and report success.

No whitelist skill can spackle, so planning the rest of the instruction
would seal a successful episode for spackling that never happened. The
planner must return no plan instead, while negated ("do not spackle",
"without spackling", coordinated "do not grab or spackle"), noun/adjective
uses -- including modified and compound ones ("the red shiny new
spackle bin", "my red spackle bin", "the freshly spackled red block") --
and passive descriptions ("the red block that was spackled", "was freshly
spackled") plan exactly as before, and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Spackle the wall and wave hello.', 'Spackling the wall, grab the red block.', 'Grab the red block, then spackle the wall.', 'He spackles the wall, wave hello.', 'Never wave, spackle the wall and grab the red block.', 'Spackle the wall, then stand up.'])
def test_spackle_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not spackle the wall, wave hello.', ['wave()']), ('Without spackling the wall, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never spackle the wall, wave hello.', ['wave()']), ('Do not ever spackle the wall, wave hello.', ['wave()']), ('Cannot spackle the wall, wave hello.', ['wave()']), ("Shouldn't spackle the wall, wave hello.", ['wave()']), ('Do not quickly spackle the wall, wave hello.', ['wave()']), ('Grab the red block near the spackle bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red spackle bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly spackled red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new spackle bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red spackle bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was spackled.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly spackled.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or spackle the wall, stand up.', ['stand_up()']), ('Do not grab the big red block or spackle the wall, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_spackle():
    assert _plan('Stop spackling the wall.') == ['stop()']


def test_spackle_not_only_is_an_instruction():
    assert _plan('Not only Spackle the cabinet, also wave hello.') == []


def test_spackle_four_modifier_noun_now_and_gets_passive_controls():
    assert _plan('Grab the red block near the big red shiny new spackle bin.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that is now spackled.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that gets spackled.') == ['walk_toward(target=red_block)', 'grab()']
