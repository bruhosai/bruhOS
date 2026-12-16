"""Backstitch instruction must not plan the rest and report success.

No whitelist skill can backstitch, so planning the rest of the instruction
would seal a successful episode for backstitching that never happened. The
planner must return no plan instead, while negated ("do not backstitch",
"without backstitching", coordinated "do not grab or backstitch"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old backstitch bin", "my red backstitch bin", "the freshly backstitched red block") --
and passive descriptions ("the red block that was backstitched", "was just
backstitched", "that got backstitched", "that is getting backstitched") plan exactly as
before, and stop still wins. "Do not only backstitch ..." stays an
instruction; "do not ever again backstitch ..." does not. The noun
exemption never covers a subject verb phrase ("The robot backstitches
the seam", "The robot must backstitch the seam"), while the demonstrative form
"Grab that freshly backstitched red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Backstitch the seam and wave hello.', 'Backstitching the seam, grab the red block.', 'Grab the red block, then backstitch the seam.', 'He backstitches the seam, wave hello.', 'Never wave, backstitch the seam and grab the red block.', 'Backstitch the seam, then stand up.'])
def test_backstitch_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not backstitch the seam, wave hello.', ['wave()']), ('Without backstitching the seam, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never backstitch the seam, wave hello.', ['wave()']), ('Do not ever backstitch the seam, wave hello.', ['wave()']), ('Cannot backstitch the seam, wave hello.', ['wave()']), ("Shouldn't backstitch the seam, wave hello.", ['wave()']), ('Do not quickly backstitch the seam, wave hello.', ['wave()']), ('Grab the red block near the backstitch bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red backstitch bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly backstitched red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old backstitch bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red backstitch bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was backstitched.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly backstitched.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got backstitched.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets backstitched every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting backstitched.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or backstitch the seam, stand up.', ['stand_up()']), ('Do not grab the big red block or backstitch the seam, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_backstitch():
    assert _plan('Stop backstitching the seam.') == ['stop()']


def test_backstitch_review_controls():
    assert _plan('Do not only backstitch the seam, wave hello.') == []
    assert _plan('Do not ever again backstitch the seam, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now backstitched.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just backstitched.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot backstitches the seam, wave hello.') == []
    assert _plan('The robot must backstitch the seam, wave hello.') == []
    assert _plan('Grab that freshly backstitched red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('The robots backstitch seams, wave hello.', []), ('The big robots backstitch seams, wave hello.', []), ('The robots quickly backstitch seams, wave hello.', []), ('Do not just backstitch the seam, wave hello.', ['wave()']), ('Do not now backstitch the seam, wave hello.', ['wave()']), ('Grab the red block near the glass backstitch bin.', ['walk_toward(target=red_block)', 'grab()'])])
def test_backstitch_plural_subject_and_just_negation_controls(text, expected):
    assert _plan(text) == expected


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or backstitch the wall.', []), ('Do not merely backstitch the wall, wave hello.', []), ('Do not simply backstitch the wall, wave hello.', []), ('Do not grab or backstitch the wall, wave hello.', ['wave()']), ('Do not grab the big red block or backstitch the wall, wave hello.', ['wave()']), ('The robots backstitch seams, wave hello.', []), ('The big robots backstitch seams, wave hello.', []), ('The robots quickly backstitch seams, wave hello.', []), ('Do not just backstitch the seam, wave hello.', ['wave()']), ('Do not now backstitch the seam, wave hello.', ['wave()']), ('Grab the red block near the glass backstitch bin.', ['walk_toward(target=red_block)', 'grab()'])])
def test_backstitch_clause_boundary_and_merely_controls(text, expected):
    assert _plan(text) == expected
