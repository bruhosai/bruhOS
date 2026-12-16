"""Dovetail instruction must not plan the rest and report success.

No whitelist skill can dovetail, so planning the rest of the instruction
would seal a successful episode for dovetailing that never happened. The
planner must return no plan instead, while negated ("do not dovetail",
"without dovetailing", coordinated "do not grab or dovetail"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old dovetail bin", "my red dovetail bin", "the freshly dovetailed red block") --
and passive descriptions ("the red block that was dovetailed", "was just
dovetailed", "that got dovetailed", "that is getting dovetailed") plan exactly as
before, and stop still wins. "Do not only dovetail ..." stays an
instruction; "do not ever again dovetail ..." does not. The noun
exemption never covers a subject verb phrase ("The robot dovetails
the boards", "The robot must dovetail the boards"), while the demonstrative form
"Grab that freshly dovetailed red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Dovetail the boards and wave hello.', 'Dovetailing the boards, grab the red block.', 'Grab the red block, then dovetail the boards.', 'He dovetails the boards, wave hello.', 'Never wave, dovetail the boards and grab the red block.', 'Dovetail the boards, then stand up.'])
def test_dovetail_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not dovetail the boards, wave hello.', ['wave()']), ('Without dovetailing the boards, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never dovetail the boards, wave hello.', ['wave()']), ('Do not ever dovetail the boards, wave hello.', ['wave()']), ('Cannot dovetail the boards, wave hello.', ['wave()']), ("Shouldn't dovetail the boards, wave hello.", ['wave()']), ('Do not quickly dovetail the boards, wave hello.', ['wave()']), ('Grab the red block near the dovetail bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red dovetail bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly dovetailed red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old dovetail bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red dovetail bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was dovetailed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly dovetailed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got dovetailed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets dovetailed every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting dovetailed.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or dovetail the boards, stand up.', ['stand_up()']), ('Do not grab the big red block or dovetail the boards, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_dovetail():
    assert _plan('Stop dovetailing the boards.') == ['stop()']


def test_dovetail_review_controls():
    assert _plan('Do not only dovetail the boards, wave hello.') == []
    assert _plan('Do not ever again dovetail the boards, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now dovetailed.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just dovetailed.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot dovetails the boards, wave hello.') == []
    assert _plan('The robot must dovetail the boards, wave hello.') == []
    assert _plan('Grab that freshly dovetailed red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or dovetail the wall.', []), ('Do not merely dovetail the wall, wave hello.', []), ('Do not simply dovetail the wall, wave hello.', []), ('Do not grab or dovetail the wall, wave hello.', ['wave()']), ('Do not grab the big red block or dovetail the wall, wave hello.', ['wave()']), ('The robots dovetail seams, wave hello.', []), ('The big robots dovetail seams, wave hello.', []), ('The robots quickly dovetail seams, wave hello.', []), ('Do not just dovetail the seam, wave hello.', ['wave()']), ('Do not now dovetail the seam, wave hello.', ['wave()']), ('Grab the red block near the glass dovetail bin.', ['walk_toward(target=red_block)', 'grab()'])])
def test_dovetail_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
