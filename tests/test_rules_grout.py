"""Grout instruction must not plan the rest and report success.

No whitelist skill can grout, so planning the rest of the instruction
would seal a successful episode for grouting that never happened. The
planner must return no plan instead, while negated ("do not grout",
"without grouting", coordinated "do not grab or grout"), noun/adjective
uses -- including modified and compound ones ("the red shiny new
grout bin", "my red grout bin", "the freshly grouted red block") --
and passive descriptions ("the red block that was grouted", "was freshly
grouted") plan exactly as before, and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Grout the tiles and wave hello.', 'Grouting the tiles, grab the red block.', 'Grab the red block, then grout the tiles.', 'He grouts the tiles, wave hello.', 'Never wave, grout the tiles and grab the red block.', 'Grout the tiles, then stand up.'])
def test_grout_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grout the tiles, wave hello.', ['wave()']), ('Without grouting the tiles, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never grout the tiles, wave hello.', ['wave()']), ('Do not ever grout the tiles, wave hello.', ['wave()']), ('Cannot grout the tiles, wave hello.', ['wave()']), ("Shouldn't grout the tiles, wave hello.", ['wave()']), ('Do not quickly grout the tiles, wave hello.', ['wave()']), ('Grab the red block near the grout bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red grout bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly grouted red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new grout bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red grout bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was grouted.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly grouted.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or grout the tiles, stand up.', ['stand_up()']), ('Do not grab the big red block or grout the tiles, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_grout():
    assert _plan('Stop grouting the tiles.') == ['stop()']


def test_grout_not_only_is_an_instruction():
    assert _plan('Not only Grout the cabinet, also wave hello.') == []


def test_grout_four_modifier_noun_now_and_gets_passive_controls():
    assert _plan('Grab the red block near the big red shiny new grout bin.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that is now grouted.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that gets grouted.') == ['walk_toward(target=red_block)', 'grab()']
