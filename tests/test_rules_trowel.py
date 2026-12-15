"""Trowel instruction must not plan the rest and report success.

No whitelist skill can trowel, so planning the rest of the instruction
would seal a successful episode for troweling that never happened. The
planner must return no plan instead, while negated ("do not trowel",
"without troweling", coordinated "do not grab or trowel"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old trowel bin", "my red trowel bin", "the freshly troweled red block") --
and passive descriptions ("the red block that was troweled", "was just
troweled", "that got troweled", "that is getting troweled") plan exactly as
before, and stop still wins. "Do not only trowel ..." stays an
instruction; "do not ever again trowel ..." does not. The noun
exemption never covers a subject verb phrase ("The robot trowels
the plaster", "The robot must trowel the plaster"), while the demonstrative form
"Grab that freshly troweled red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Trowel the plaster and wave hello.', 'Troweling the plaster, grab the red block.', 'Grab the red block, then trowel the plaster.', 'He trowels the plaster, wave hello.', 'Never wave, trowel the plaster and grab the red block.', 'Trowel the plaster, then stand up.'])
def test_trowel_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not trowel the plaster, wave hello.', ['wave()']), ('Without troweling the plaster, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never trowel the plaster, wave hello.', ['wave()']), ('Do not ever trowel the plaster, wave hello.', ['wave()']), ('Cannot trowel the plaster, wave hello.', ['wave()']), ("Shouldn't trowel the plaster, wave hello.", ['wave()']), ('Do not quickly trowel the plaster, wave hello.', ['wave()']), ('Grab the red block near the trowel bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red trowel bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly troweled red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old trowel bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red trowel bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was troweled.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly troweled.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got troweled.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets troweled every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting troweled.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or trowel the plaster, stand up.', ['stand_up()']), ('Do not grab the big red block or trowel the plaster, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_trowel():
    assert _plan('Stop troweling the plaster.') == ['stop()']


def test_trowel_review_controls():
    assert _plan('Do not only trowel the plaster, wave hello.') == []
    assert _plan('Do not ever again trowel the plaster, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now troweled.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just troweled.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot trowels the plaster, wave hello.') == []
    assert _plan('The robot must trowel the plaster, wave hello.') == []
    assert _plan('Grab that freshly troweled red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or trowel the wall.', []), ('Do not merely trowel the wall, wave hello.', []), ('Do not simply trowel the wall, wave hello.', []), ('Do not solely trowel the wall, wave hello.', []), ('Grab the red block, neither wave nor trowel the wall.', ['wave()']), ('Refrain from troweling the wall, wave hello.', ['wave()']), ('Avoid troweling the wall, wave hello.', ['wave()']), ('Skip troweling the wall, wave hello.', ['wave()']), ('The robots in the lab trowel seams, wave hello.', []), ('The robots that work trowel seams, wave hello.', []), ('The police trowel trays, wave hello.', []), ('The alumni trowel trays, wave hello.', []), ('Do not grab the big red block near the blue box or trowel the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly troweled.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently troweled.', ['walk_toward(target=red_block)', 'grab()']), ('Troweling is slow, wave hello.', ['wave()']), ('Trowel bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('The robots trowel seams, wave hello.', []), ('The big robots trowel seams, wave hello.', []), ('The robots quickly trowel seams, wave hello.', []), ('Do not just trowel the seam, wave hello.', ['wave()']), ('Do not now trowel the seam, wave hello.', ['wave()']), ('Grab the red block near the glass trowel bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children trowel hides, wave hello.', []), ('The robots do trowel hides, wave hello.', []), ('Do not grab the block, wave or trowel the wall, stand up.', []), ('The robots often trowel seams, wave hello.', []), ('The robots together trowel seams, wave hello.', [])])
def test_trowel_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or trowel the wall.', []), ('Do not merely trowel the wall, wave hello.', []), ('Do not simply trowel the wall, wave hello.', []), ('Do not solely trowel the wall, wave hello.', []), ('Do not grab or trowel the wall, wave hello.', ['wave()']), ('Do not grab the big red block or trowel the wall, wave hello.', ['wave()']), ('Grab the red block, neither wave nor trowel the wall.', ['walk_toward(target=red_block)', 'grab()']), ('Refrain from troweling the wall, wave hello.', ['wave()']), ('Avoid troweling the wall, wave hello.', ['wave()']), ('Skip troweling the wall, wave hello.', ['wave()']), ('The robots in the lab trowel seams, wave hello.', []), ('The robots that work trowel seams, wave hello.', []), ('The police trowel trays, wave hello.', []), ('The alumni trowel trays, wave hello.', []), ('Do not grab the big red block near the blue box or trowel the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly troweled.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently troweled.', ['walk_toward(target=red_block)', 'grab()']), ('Troweling is slow, wave hello.', ['wave()']), ('Trowel bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the trowels.', ['walk_toward(target=red_block)', 'grab()']), ('Get the interlining troweled, wave hello.', []), ('Do a trowel wave.', []), ('Do not grab and trowel the wall, wave hello.', ['wave()']), ('Do not under any circumstances trowel the wall, wave hello.', ['wave()']), ('Tr owel the wall and wave hello.', []), ('Do not tr owel the wall, wave hello.', ['wave()']), ('Grab the red block and use the trowel on it.', []), ('Grab the red block and apply the trowel to it.', []), ('Wave hello and pour the trowel on the block.', []), ('Grab the red block near the trowel on the table.', ['walk_toward(target=red_block)', 'grab()']), ('Trowel is slow, wave hello.', ['wave()']), ('Trowel coat is red, wave hello.', ['wave()']), ('The robots in the big red old lab trowel seams, wave hello.', []), ('The robots that work in the big lab trowel seams, wave hello.', []), ('Grab the red block troweled yesterday.', ['walk_toward(target=red_block)', 'grab()']), ('Get the red block troweled, wave hello.', []), ('Grab the red block that remains troweled.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that seems troweled.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or wave or trowel the wall, stand up.', ['stand_up()']), ('Do not grab, wave, or trowel the wall, stand up.', ['stand_up()']), ('No more troweling, wave hello.', ['wave()']), ('Instead of troweling, wave hello.', ['wave()']), ('Rather than trowel the wall, wave hello.', ['wave()']), ('Instead of waving, trowel the wall.', []), ('Trowel-free boards are red, wave hello.', ['wave()']), ('Trowelling the wall, wave hello.', []), ('Grab the red block that was trowelled.', ['walk_toward(target=red_block)', 'grab()']), ('The robots trowel seams, wave hello.', []), ('The big robots trowel seams, wave hello.', []), ('The robots quickly trowel seams, wave hello.', []), ('Do not just trowel the seam, wave hello.', ['wave()']), ('Do not now trowel the seam, wave hello.', ['wave()']), ('Grab the red block near the glass trowel bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children trowel hides, wave hello.', []), ('The robots do trowel hides, wave hello.', []), ('Do not grab the block, wave or trowel the wall, stand up.', []), ('The robots often trowel seams, wave hello.', []), ('The robots together trowel seams, wave hello.', [])])
def test_trowel_clause_boundary_and_merely_controls(text, expected):
    assert _plan(text) == expected
