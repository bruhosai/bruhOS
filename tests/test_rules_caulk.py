"""Caulk instruction must not plan the rest and report success.

No whitelist skill can caulk, so planning the rest of the instruction
would seal a successful episode for caulking that never happened. The
planner must return no plan instead, while negated ("do not caulk",
"without caulking", coordinated "do not grab or caulk"), noun/adjective
uses -- including modified and compound ones ("the red shiny new
caulk bin", "my red caulk bin", "the freshly caulked red block") --
and passive descriptions ("the red block that was caulked", "was freshly
caulked") plan exactly as before, and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Caulk the window and wave hello.', 'Caulking the window, grab the red block.', 'Grab the red block, then caulk the window.', 'He caulks the window, wave hello.', 'Never wave, caulk the window and grab the red block.', 'Caulk the window, then stand up.'])
def test_caulk_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not caulk the window, wave hello.', ['wave()']), ('Without caulking the window, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never caulk the window, wave hello.', ['wave()']), ('Do not ever caulk the window, wave hello.', ['wave()']), ('Cannot caulk the window, wave hello.', ['wave()']), ("Shouldn't caulk the window, wave hello.", ['wave()']), ('Do not quickly caulk the window, wave hello.', ['wave()']), ('Grab the red block near the caulk bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red caulk bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly caulked red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new caulk bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red caulk bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was caulked.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly caulked.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or caulk the window, stand up.', ['stand_up()']), ('Do not grab the big red block or caulk the window, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_caulk():
    assert _plan('Stop caulking the window.') == ['stop()']


def test_caulk_not_only_is_an_instruction():
    assert _plan('Not only Caulk the cabinet, also wave hello.') == []


def test_caulk_four_modifier_noun_now_and_gets_passive_controls():
    assert _plan('Grab the red block near the big red shiny new caulk bin.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that is now caulked.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that gets caulked.') == ['walk_toward(target=red_block)', 'grab()']
