"""Degas instruction must not plan the rest and report success.

No whitelist skill can degas, so planning the rest of the instruction
would seal a successful episode for degassing that never happened. The
planner must return no plan instead, while negated ("do not degas",
"without degassing", coordinated "do not grab or degas"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old degas bin", "my red degas bin", "the freshly degassed red block") --
and passive descriptions ("the red block that was degassed", "was just
degassed", "that got degassed", "that is getting degassed") plan exactly as
before, and stop still wins. "Do not only degas ..." stays an
instruction; "do not ever again degas ..." does not. The noun
exemption never covers a subject verb phrase ("The robot degasses
the dough", "The robot must degas the dough"), while the demonstrative form
"Grab that freshly degassed red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Degas the dough and wave hello.', 'Degassing the dough, grab the red block.', 'Grab the red block, then degas the dough.', 'He degasses the dough, wave hello.', 'Never wave, degas the dough and grab the red block.', 'Degas the dough, then stand up.'])
def test_degas_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not degas the dough, wave hello.', ['wave()']), ('Without degassing the dough, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never degas the dough, wave hello.', ['wave()']), ('Do not ever degas the dough, wave hello.', ['wave()']), ('Cannot degas the dough, wave hello.', ['wave()']), ("Shouldn't degas the dough, wave hello.", ['wave()']), ('Do not quickly degas the dough, wave hello.', ['wave()']), ('Grab the red block near the degas bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red degas bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly degassed red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old degas bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red degas bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was degassed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly degassed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got degassed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets degassed every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting degassed.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or degas the dough, stand up.', ['stand_up()']), ('Do not grab the big red block or degas the dough, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_degas():
    assert _plan('Stop degassing the dough.') == ['stop()']


def test_degas_review_controls():
    assert _plan('Do not only degas the dough, wave hello.') == []
    assert _plan('Do not ever again degas the dough, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now degassed.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just degassed.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot degasses the dough, wave hello.') == []
    assert _plan('The robot must degas the dough, wave hello.') == []
    assert _plan('Grab that freshly degassed red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or degas the wall.', []), ('Do not merely degas the wall, wave hello.', []), ('Do not simply degas the wall, wave hello.', []), ('Do not solely degas the wall, wave hello.', []), ('Do not grab or degas the wall, wave hello.', ['wave()']), ('Do not grab the big red block or degas the wall, wave hello.', ['wave()']), ('Grab the red block, neither wave nor degas the wall.', ['walk_toward(target=red_block)', 'grab()']), ('Refrain from degassing the wall, wave hello.', ['wave()']), ('Avoid degassing the wall, wave hello.', ['wave()']), ('Skip degassing the wall, wave hello.', ['wave()']), ('The robots in the lab degas seams, wave hello.', []), ('The robots that work degas seams, wave hello.', []), ('The police degas trays, wave hello.', []), ('The alumni degas trays, wave hello.', []), ('Do not grab the big red block near the blue box or degas the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly degassed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently degassed.', ['walk_toward(target=red_block)', 'grab()']), ('Degassing is slow, wave hello.', ['wave()']), ('Degas bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the degasses.', ['walk_toward(target=red_block)', 'grab()']), ('Get the interlining degassed, wave hello.', []), ('Do a degas wave.', []), ('Do not grab and degas the wall, wave hello.', ['wave()']), ('Do not under any circumstances degas the wall, wave hello.', ['wave()']), ('De gas the wall and wave hello.', []), ('Do not de gas the wall, wave hello.', ['wave()']), ('The robots degas seams, wave hello.', []), ('The big robots degas seams, wave hello.', []), ('The robots quickly degas seams, wave hello.', []), ('Do not just degas the seam, wave hello.', ['wave()']), ('Do not now degas the seam, wave hello.', ['wave()']), ('Grab the red block near the glass degas bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children degas hides, wave hello.', []), ('The robots do degas hides, wave hello.', []), ('Do not grab the block, wave or degas the wall, stand up.', []), ('The robots often degas seams, wave hello.', []), ('The robots together degas seams, wave hello.', [])])
def test_degas_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
