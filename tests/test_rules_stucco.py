"""Stucco instruction must not plan the rest and report success.

No whitelist skill can stucco, so planning the rest of the instruction
would seal a successful episode for stuccoing that never happened. The
planner must return no plan instead, while negated ("do not stucco",
"without stuccoing", coordinated "do not grab or stucco"), noun/adjective
uses -- including modified and compound ones ("the red shiny new
stucco bin", "my red stucco bin", "the freshly stuccoed red block") --
and passive descriptions ("the red block that was stuccoed", "was freshly
stuccoed") plan exactly as before, and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Stucco the wall and wave hello.', 'Stuccoing the wall, grab the red block.', 'Grab the red block, then stucco the wall.', 'He stuccoes the wall, wave hello.', 'Never wave, stucco the wall and grab the red block.', 'Stucco the wall, then stand up.'])
def test_stucco_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not stucco the wall, wave hello.', ['wave()']), ('Without stuccoing the wall, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never stucco the wall, wave hello.', ['wave()']), ('Do not ever stucco the wall, wave hello.', ['wave()']), ('Cannot stucco the wall, wave hello.', ['wave()']), ("Shouldn't stucco the wall, wave hello.", ['wave()']), ('Do not quickly stucco the wall, wave hello.', ['wave()']), ('Grab the red block near the stucco bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red stucco bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly stuccoed red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new stucco bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red stucco bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was stuccoed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly stuccoed.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or stucco the wall, stand up.', ['stand_up()']), ('Do not grab the big red block or stucco the wall, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_stucco():
    assert _plan('Stop stuccoing the wall.') == ['stop()']


def test_stucco_not_only_is_an_instruction():
    assert _plan('Not only Stucco the cabinet, also wave hello.') == []


def test_stucco_four_modifier_noun_now_and_gets_passive_controls():
    assert _plan('Grab the red block near the big red shiny new stucco bin.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that is now stuccoed.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that gets stuccoed.') == ['walk_toward(target=red_block)', 'grab()']
