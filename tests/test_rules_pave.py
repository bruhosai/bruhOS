"""Pave instruction must not plan the rest and report success.

No whitelist skill can pave, so planning the rest of the instruction
would seal a successful episode for paving that never happened. The
planner must return no plan instead, while negated ("do not pave",
"without paving", coordinated "do not grab or pave"), noun/adjective
uses -- including modified and compound ones ("the red shiny new
pave bin", "my red pave bin", "the freshly paved red block") --
and passive descriptions ("the red block that was paved", "was freshly
paved") plan exactly as before, and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Pave the driveway and wave hello.', 'Paving the driveway, grab the red block.', 'Grab the red block, then pave the driveway.', 'He paves the driveway, wave hello.', 'Never wave, pave the driveway and grab the red block.', 'Pave the driveway, then stand up.'])
def test_pave_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not pave the driveway, wave hello.', ['wave()']), ('Without paving the driveway, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never pave the driveway, wave hello.', ['wave()']), ('Do not ever pave the driveway, wave hello.', ['wave()']), ('Cannot pave the driveway, wave hello.', ['wave()']), ("Shouldn't pave the driveway, wave hello.", ['wave()']), ('Do not quickly pave the driveway, wave hello.', ['wave()']), ('Grab the red block near the pave bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red pave bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly paved red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new pave bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red pave bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was paved.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly paved.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or pave the driveway, stand up.', ['stand_up()']), ('Do not grab the big red block or pave the driveway, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_pave():
    assert _plan('Stop paving the driveway.') == ['stop()']


def test_pave_not_only_is_an_instruction():
    assert _plan('Not only Pave the cabinet, also wave hello.') == []


def test_pave_four_modifier_noun_now_and_gets_passive_controls():
    assert _plan('Grab the red block near the big red shiny new pave bin.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that is now paved.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that gets paved.') == ['walk_toward(target=red_block)', 'grab()']
