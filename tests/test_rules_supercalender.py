"""Supercalender instruction must not plan the rest and report success.

No whitelist skill can supercalender, so planning the rest of the instruction
would seal a successful episode for supercalendering that never happened. The
planner must return no plan instead, while negated ("do not supercalender",
"without supercalendering", coordinated "do not grab or supercalender"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old supercalender bin", "my red supercalender bin", "the freshly supercalendered red block") --
and passive descriptions ("the red block that was supercalendered", "was just
supercalendered", "that got supercalendered", "that is getting supercalendered") plan exactly as
before, and stop still wins. "Do not only supercalender ..." stays an
instruction; "do not ever again supercalender ..." does not. The noun
exemption never covers a subject verb phrase ("The robot supercalenders
the paper", "The robot must supercalender the paper"), while the demonstrative form
"Grab that freshly supercalendered red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Supercalender the paper and wave hello.', 'Supercalendering the paper, grab the red block.', 'Grab the red block, then supercalender the paper.', 'He supercalenders the paper, wave hello.', 'Never wave, supercalender the paper and grab the red block.', 'Supercalender the paper, then stand up.'])
def test_supercalender_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not supercalender the paper, wave hello.', ['wave()']), ('Without supercalendering the paper, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never supercalender the paper, wave hello.', ['wave()']), ('Do not ever supercalender the paper, wave hello.', ['wave()']), ('Cannot supercalender the paper, wave hello.', ['wave()']), ("Shouldn't supercalender the paper, wave hello.", ['wave()']), ('Do not quickly supercalender the paper, wave hello.', ['wave()']), ('Grab the red block near the supercalender bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red supercalender bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly supercalendered red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old supercalender bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red supercalender bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was supercalendered.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly supercalendered.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got supercalendered.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets supercalendered every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting supercalendered.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or supercalender the paper, stand up.', ['stand_up()']), ('Do not grab the big red block or supercalender the paper, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_supercalender():
    assert _plan('Stop supercalendering the paper.') == ['stop()']


def test_supercalender_review_controls():
    assert _plan('Do not only supercalender the paper, wave hello.') == []
    assert _plan('Do not ever again supercalender the paper, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now supercalendered.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just supercalendered.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot supercalenders the paper, wave hello.') == []
    assert _plan('The robot must supercalender the paper, wave hello.') == []
    assert _plan('Grab that freshly supercalendered red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or supercalender the wall.', []), ('Do not merely supercalender the wall, wave hello.', []), ('Do not simply supercalender the wall, wave hello.', []), ('Do not solely supercalender the wall, wave hello.', []), ('Do not grab or supercalender the wall, wave hello.', ['wave()']), ('Do not grab the big red block or supercalender the wall, wave hello.', ['wave()']), ('The robots supercalender seams, wave hello.', []), ('The big robots supercalender seams, wave hello.', []), ('The robots quickly supercalender seams, wave hello.', []), ('Do not just supercalender the seam, wave hello.', ['wave()']), ('Do not now supercalender the seam, wave hello.', ['wave()']), ('Grab the red block near the glass supercalender bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children supercalender hides, wave hello.', []), ('The robots do supercalender hides, wave hello.', []), ('Do not grab the block, wave or supercalender the wall, stand up.', [])])
def test_supercalender_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or supercalender the wall.', []), ('Do not merely supercalender the wall, wave hello.', []), ('Do not simply supercalender the wall, wave hello.', []), ('Do not solely supercalender the wall, wave hello.', []), ('Do not grab or supercalender the wall, wave hello.', ['wave()']), ('Do not grab the big red block or supercalender the wall, wave hello.', ['wave()']), ('Grab the red block, neither wave nor supercalender the wall.', ['walk_toward(target=red_block)', 'grab()']), ('Refrain from supercalendering the wall, wave hello.', ['wave()']), ('Avoid supercalendering the wall, wave hello.', ['wave()']), ('Skip supercalendering the wall, wave hello.', ['wave()']), ('The robots supercalender seams, wave hello.', []), ('The big robots supercalender seams, wave hello.', []), ('The robots quickly supercalender seams, wave hello.', []), ('Do not just supercalender the seam, wave hello.', ['wave()']), ('Do not now supercalender the seam, wave hello.', ['wave()']), ('Grab the red block near the glass supercalender bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children supercalender hides, wave hello.', []), ('The robots do supercalender hides, wave hello.', []), ('Do not grab the block, wave or supercalender the wall, stand up.', []), ('The robots often supercalender seams, wave hello.', []), ('The robots together supercalender seams, wave hello.', [])])
def test_supercalender_clause_boundary_and_merely_controls(text, expected):
    assert _plan(text) == expected


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or supercalender the wall.', []), ('Do not merely supercalender the wall, wave hello.', []), ('Do not simply supercalender the wall, wave hello.', []), ('Do not solely supercalender the wall, wave hello.', []), ('Do not grab or supercalender the wall, wave hello.', ['wave()']), ('Do not grab the big red block or supercalender the wall, wave hello.', ['wave()']), ('Grab the red block, neither wave nor supercalender the wall.', ['walk_toward(target=red_block)', 'grab()']), ('Refrain from supercalendering the wall, wave hello.', ['wave()']), ('Avoid supercalendering the wall, wave hello.', ['wave()']), ('Skip supercalendering the wall, wave hello.', ['wave()']), ('The robots in the lab supercalender seams, wave hello.', []), ('The robots that work supercalender seams, wave hello.', []), ('The police supercalender trays, wave hello.', []), ('The alumni supercalender trays, wave hello.', []), ('Do not grab the big red block near the blue box or supercalender the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly supercalendered.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently supercalendered.', ['walk_toward(target=red_block)', 'grab()']), ('Supercalendering is slow, wave hello.', ['wave()']), ('Supercalender bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the supercalenders.', ['walk_toward(target=red_block)', 'grab()']), ('Get the interlining supercalendered, wave hello.', []), ('Do a supercalender wave.', []), ('Do not grab and supercalender the wall, wave hello.', ['wave()']), ('Do not under any circumstances supercalender the wall, wave hello.', ['wave()']), ('Su percalender the wall and wave hello.', []), ('Do not su percalender the wall, wave hello.', ['wave()']), ('Grab the red block and use the supercalender on it.', []), ('Grab the red block and apply the supercalender to it.', []), ('Wave hello and pour the supercalender on the block.', []), ('Grab the red block near the supercalender on the table.', ['walk_toward(target=red_block)', 'grab()']), ('Supercalender is slow, wave hello.', ['wave()']), ('Supercalender coat is red, wave hello.', ['wave()']), ('The robots in the big red old lab supercalender seams, wave hello.', []), ('The robots that work in the big lab supercalender seams, wave hello.', []), ('Grab the red block supercalendered yesterday.', ['walk_toward(target=red_block)', 'grab()']), ('Get the red block supercalendered, wave hello.', []), ('Grab the red block that remains supercalendered.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that seems supercalendered.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or wave or supercalender the wall, stand up.', ['stand_up()']), ('Do not grab, wave, or supercalender the wall, stand up.', ['stand_up()']), ('No more supercalendering, wave hello.', ['wave()']), ('Instead of supercalendering, wave hello.', ['wave()']), ('Rather than supercalender the wall, wave hello.', ['wave()']), ('Instead of waving, supercalender the wall.', []), ('Supercalender-free boards are red, wave hello.', ['wave()']), ('Supercalendering the board is slow, wave hello.', ['wave()']), ('Supercalendering seams takes time, wave hello.', ['wave()']), ('Supercalendering the board, grab the red block.', []), ('Sup-ercalender the wall and wave hello.', []), ('Grab the red block supercalendered yesterday.', ['walk_toward(target=red_block)', 'grab()']), ('Get the red block supercalendered, wave hello.', []), ('The robots supercalender seams, wave hello.', []), ('The big robots supercalender seams, wave hello.', []), ('The robots quickly supercalender seams, wave hello.', []), ('Do not just supercalender the seam, wave hello.', ['wave()']), ('Do not now supercalender the seam, wave hello.', ['wave()']), ('Grab the red block near the glass supercalender bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children supercalender hides, wave hello.', []), ('The robots do supercalender hides, wave hello.', []), ('Do not grab the block, wave or supercalender the wall, stand up.', []), ('The robots often supercalender seams, wave hello.', []), ('The robots together supercalender seams, wave hello.', [])])
def test_supercalender_clause_boundary_and_merely_controls_v2(text, expected):
    assert _plan(text) == expected
