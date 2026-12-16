"""Thatch instruction must not plan the rest and report success.

No whitelist skill can thatch, so planning the rest of the instruction
would seal a successful episode for thatching that never happened. The
planner must return no plan instead, while negated ("do not thatch",
"without thatching", coordinated "do not grab or thatch"), noun/adjective
uses -- including modified and compound ones ("the red shiny new
thatch bin", "my red thatch bin", "the freshly thatched red block") --
and passive descriptions ("the red block that was thatched", "was freshly
thatched") plan exactly as before, and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Thatch the roof and wave hello.', 'Thatching the roof, grab the red block.', 'Grab the red block, then thatch the roof.', 'He thatches the roof, wave hello.', 'Never wave, thatch the roof and grab the red block.', 'Thatch the roof, then stand up.'])
def test_thatch_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not thatch the roof, wave hello.', ['wave()']), ('Without thatching the roof, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never thatch the roof, wave hello.', ['wave()']), ('Do not ever thatch the roof, wave hello.', ['wave()']), ('Cannot thatch the roof, wave hello.', ['wave()']), ("Shouldn't thatch the roof, wave hello.", ['wave()']), ('Do not quickly thatch the roof, wave hello.', ['wave()']), ('Grab the red block near the thatch bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red thatch bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly thatched red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new thatch bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red thatch bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was thatched.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly thatched.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or thatch the roof, stand up.', ['stand_up()']), ('Do not grab the big red block or thatch the roof, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_thatch():
    assert _plan('Stop thatching the roof.') == ['stop()']


def test_thatch_not_only_is_an_instruction():
    assert _plan('Not only Thatch the cabinet, also wave hello.') == []


def test_thatch_four_modifier_noun_now_and_gets_passive_controls():
    assert _plan('Grab the red block near the big red shiny new thatch bin.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that is now thatched.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that gets thatched.') == ['walk_toward(target=red_block)', 'grab()']
