"""Calender instruction must not plan the rest and report success.

No whitelist skill can calender, so planning the rest of the instruction
would seal a successful episode for calendering that never happened. The
planner must return no plan instead, while negated ("do not calender",
"without calendering", coordinated "do not grab or calender"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old calender bin", "my red calender bin", "the freshly calendered red block") --
and passive descriptions ("the red block that was calendered", "was just
calendered", "that got calendered", "that is getting calendered") plan exactly as
before, and stop still wins. "Do not only calender ..." stays an
instruction; "do not ever again calender ..." does not. The noun
exemption never covers a subject verb phrase ("The robot calenders
the fabric", "The robot must calender the fabric"), while the demonstrative form
"Grab that freshly calendered red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Calender the fabric and wave hello.', 'Calendering the fabric, grab the red block.', 'Grab the red block, then calender the fabric.', 'He calenders the fabric, wave hello.', 'Never wave, calender the fabric and grab the red block.', 'Calender the fabric, then stand up.'])
def test_calender_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not calender the fabric, wave hello.', ['wave()']), ('Without calendering the fabric, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never calender the fabric, wave hello.', ['wave()']), ('Do not ever calender the fabric, wave hello.', ['wave()']), ('Cannot calender the fabric, wave hello.', ['wave()']), ("Shouldn't calender the fabric, wave hello.", ['wave()']), ('Do not quickly calender the fabric, wave hello.', ['wave()']), ('Grab the red block near the calender bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red calender bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly calendered red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old calender bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red calender bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was calendered.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly calendered.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got calendered.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets calendered every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting calendered.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or calender the fabric, stand up.', ['stand_up()']), ('Do not grab the big red block or calender the fabric, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_calender():
    assert _plan('Stop calendering the fabric.') == ['stop()']


def test_calender_review_controls():
    assert _plan('Do not only calender the fabric, wave hello.') == []
    assert _plan('Do not ever again calender the fabric, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now calendered.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just calendered.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot calenders the fabric, wave hello.') == []
    assert _plan('The robot must calender the fabric, wave hello.') == []
    assert _plan('Grab that freshly calendered red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or calender the wall.', []), ('Do not merely calender the wall, wave hello.', []), ('Do not simply calender the wall, wave hello.', []), ('Do not grab or calender the wall, wave hello.', ['wave()']), ('Do not grab the big red block or calender the wall, wave hello.', ['wave()']), ('The robots calender seams, wave hello.', []), ('The big robots calender seams, wave hello.', []), ('The robots quickly calender seams, wave hello.', []), ('Do not just calender the seam, wave hello.', ['wave()']), ('Do not now calender the seam, wave hello.', ['wave()']), ('Grab the red block near the glass calender bin.', ['walk_toward(target=red_block)', 'grab()'])])
def test_calender_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
