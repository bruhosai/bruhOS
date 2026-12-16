"""Plaster instruction must not plan the rest and report success.

No whitelist skill can plaster, so planning the rest of the instruction
would seal a successful episode for plastering that never happened. The
planner must return no plan instead, while negated ("do not plaster",
"without plastering", coordinated "do not grab or plaster"), noun/adjective
uses -- including modified and compound ones ("the red shiny new
plaster bin", "my red plaster bin", "the freshly plastered red block") --
and passive descriptions ("the red block that was plastered", "was freshly
plastered") plan exactly as before, and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Plaster the wall and wave hello.', 'Plastering the wall, grab the red block.', 'Grab the red block, then plaster the wall.', 'He plasters the wall, wave hello.', 'Never wave, plaster the wall and grab the red block.', 'Plaster the wall, then stand up.'])
def test_plaster_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not plaster the wall, wave hello.', ['wave()']), ('Without plastering the wall, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never plaster the wall, wave hello.', ['wave()']), ('Do not ever plaster the wall, wave hello.', ['wave()']), ('Cannot plaster the wall, wave hello.', ['wave()']), ("Shouldn't plaster the wall, wave hello.", ['wave()']), ('Do not quickly plaster the wall, wave hello.', ['wave()']), ('Grab the red block near the plaster bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red plaster bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly plastered red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new plaster bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red plaster bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was plastered.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly plastered.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or plaster the wall, stand up.', ['stand_up()']), ('Do not grab the big red block or plaster the wall, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_plaster():
    assert _plan('Stop plastering the wall.') == ['stop()']


def test_plaster_not_only_is_an_instruction():
    assert _plan('Not only Plaster the cabinet, also wave hello.') == []


def test_plaster_four_modifier_noun_now_and_gets_passive_controls():
    assert _plan('Grab the red block near the big red shiny new plaster bin.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that is now plastered.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that gets plastered.') == ['walk_toward(target=red_block)', 'grab()']
