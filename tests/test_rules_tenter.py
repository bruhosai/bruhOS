"""Tenter instruction must not plan the rest and report success.

No whitelist skill can tenter, so planning the rest of the instruction
would seal a successful episode for tentering that never happened. The
planner must return no plan instead, while negated ("do not tenter",
"without tentering", coordinated "do not grab or tenter"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old tenter bin", "my red tenter bin", "the freshly tentered red block") --
and passive descriptions ("the red block that was tentered", "was just
tentered", "that got tentered", "that is getting tentered") plan exactly as
before, and stop still wins. "Do not only tenter ..." stays an
instruction; "do not ever again tenter ..." does not. The noun
exemption never covers a subject verb phrase ("The robot tenters
the cloth", "The robot must tenter the cloth"), while the demonstrative form
"Grab that freshly tentered red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Tenter the cloth and wave hello.', 'Tentering the cloth, grab the red block.', 'Grab the red block, then tenter the cloth.', 'He tenters the cloth, wave hello.', 'Never wave, tenter the cloth and grab the red block.', 'Tenter the cloth, then stand up.'])
def test_tenter_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not tenter the cloth, wave hello.', ['wave()']), ('Without tentering the cloth, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never tenter the cloth, wave hello.', ['wave()']), ('Do not ever tenter the cloth, wave hello.', ['wave()']), ('Cannot tenter the cloth, wave hello.', ['wave()']), ("Shouldn't tenter the cloth, wave hello.", ['wave()']), ('Do not quickly tenter the cloth, wave hello.', ['wave()']), ('Grab the red block near the tenter bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red tenter bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly tentered red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old tenter bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red tenter bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was tentered.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly tentered.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got tentered.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets tentered every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting tentered.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or tenter the cloth, stand up.', ['stand_up()']), ('Do not grab the big red block or tenter the cloth, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_tenter():
    assert _plan('Stop tentering the cloth.') == ['stop()']


def test_tenter_review_controls():
    assert _plan('Do not only tenter the cloth, wave hello.') == []
    assert _plan('Do not ever again tenter the cloth, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now tentered.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just tentered.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot tenters the cloth, wave hello.') == []
    assert _plan('The robot must tenter the cloth, wave hello.') == []
    assert _plan('Grab that freshly tentered red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or tenter the wall.', []), ('Do not merely tenter the wall, wave hello.', []), ('Do not simply tenter the wall, wave hello.', []), ('Do not solely tenter the wall, wave hello.', []), ('Do not grab or tenter the wall, wave hello.', ['wave()']), ('Do not grab the big red block or tenter the wall, wave hello.', ['wave()']), ('Grab the red block, neither wave nor tenter the wall.', ['walk_toward(target=red_block)', 'grab()']), ('Refrain from tentering the wall, wave hello.', ['wave()']), ('Avoid tentering the wall, wave hello.', ['wave()']), ('Skip tentering the wall, wave hello.', ['wave()']), ('The robots tenter seams, wave hello.', []), ('The big robots tenter seams, wave hello.', []), ('The robots quickly tenter seams, wave hello.', []), ('Do not just tenter the seam, wave hello.', ['wave()']), ('Do not now tenter the seam, wave hello.', ['wave()']), ('Grab the red block near the glass tenter bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children tenter hides, wave hello.', []), ('The robots do tenter hides, wave hello.', []), ('Do not grab the block, wave or tenter the wall, stand up.', [])])
def test_tenter_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or tenter the wall.', []), ('Do not merely tenter the wall, wave hello.', []), ('Do not simply tenter the wall, wave hello.', []), ('Do not solely tenter the wall, wave hello.', []), ('Do not grab or tenter the wall, wave hello.', ['wave()']), ('Do not grab the big red block or tenter the wall, wave hello.', ['wave()']), ('Grab the red block, neither wave nor tenter the wall.', ['walk_toward(target=red_block)', 'grab()']), ('Refrain from tentering the wall, wave hello.', ['wave()']), ('Avoid tentering the wall, wave hello.', ['wave()']), ('Skip tentering the wall, wave hello.', ['wave()']), ('The robots in the lab tenter seams, wave hello.', []), ('The robots that work tenter seams, wave hello.', []), ('The police tenter trays, wave hello.', []), ('The alumni tenter trays, wave hello.', []), ('Do not grab the big red block near the blue box or tenter the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly tentered.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently tentered.', ['walk_toward(target=red_block)', 'grab()']), ('Tentering is slow, wave hello.', ['wave()']), ('Tenter bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('The robots tenter seams, wave hello.', []), ('The big robots tenter seams, wave hello.', []), ('The robots quickly tenter seams, wave hello.', []), ('Do not just tenter the seam, wave hello.', ['wave()']), ('Do not now tenter the seam, wave hello.', ['wave()']), ('Grab the red block near the glass tenter bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children tenter hides, wave hello.', []), ('The robots do tenter hides, wave hello.', []), ('Do not grab the block, wave or tenter the wall, stand up.', []), ('The robots often tenter seams, wave hello.', []), ('The robots together tenter seams, wave hello.', [])])
def test_tenter_clause_boundary_and_merely_controls(text, expected):
    assert _plan(text) == expected
