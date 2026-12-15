"""Lockstitch instruction must not plan the rest and report success.

No whitelist skill can lockstitch, so planning the rest of the instruction
would seal a successful episode for lockstitching that never happened. The
planner must return no plan instead, while negated ("do not lockstitch",
"without lockstitching", coordinated "do not grab or lockstitch"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old lockstitch bin", "my red lockstitch bin", "the freshly lockstitched red block") --
and passive descriptions ("the red block that was lockstitched", "was just
lockstitched", "that got lockstitched", "that is getting lockstitched") plan exactly as
before, and stop still wins. "Do not only lockstitch ..." stays an
instruction; "do not ever again lockstitch ..." does not. The noun
exemption never covers a subject verb phrase ("The robot lockstitches
the seam", "The robot must lockstitch the seam"), while the demonstrative form
"Grab that freshly lockstitched red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Lockstitch the seam and wave hello.', 'Lockstitching the seam, grab the red block.', 'Grab the red block, then lockstitch the seam.', 'He lockstitches the seam, wave hello.', 'Never wave, lockstitch the seam and grab the red block.', 'Lockstitch the seam, then stand up.'])
def test_lockstitch_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not lockstitch the seam, wave hello.', ['wave()']), ('Without lockstitching the seam, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never lockstitch the seam, wave hello.', ['wave()']), ('Do not ever lockstitch the seam, wave hello.', ['wave()']), ('Cannot lockstitch the seam, wave hello.', ['wave()']), ("Shouldn't lockstitch the seam, wave hello.", ['wave()']), ('Do not quickly lockstitch the seam, wave hello.', ['wave()']), ('Grab the red block near the lockstitch bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red lockstitch bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly lockstitched red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old lockstitch bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red lockstitch bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was lockstitched.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly lockstitched.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got lockstitched.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets lockstitched every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting lockstitched.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or lockstitch the seam, stand up.', ['stand_up()']), ('Do not grab the big red block or lockstitch the seam, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_lockstitch():
    assert _plan('Stop lockstitching the seam.') == ['stop()']


def test_lockstitch_review_controls():
    assert _plan('Do not only lockstitch the seam, wave hello.') == []
    assert _plan('Do not ever again lockstitch the seam, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now lockstitched.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just lockstitched.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot lockstitches the seam, wave hello.') == []
    assert _plan('The robot must lockstitch the seam, wave hello.') == []
    assert _plan('Grab that freshly lockstitched red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or lockstitch the wall.', []), ('Do not merely lockstitch the wall, wave hello.', []), ('Do not simply lockstitch the wall, wave hello.', []), ('Do not solely lockstitch the wall, wave hello.', []), ('Do not grab or lockstitch the wall, wave hello.', ['wave()']), ('Do not grab the big red block or lockstitch the wall, wave hello.', ['wave()']), ('Grab the red block, neither wave nor lockstitch the wall.', ['walk_toward(target=red_block)', 'grab()']), ('Refrain from lockstitching the wall, wave hello.', ['wave()']), ('Avoid lockstitching the wall, wave hello.', ['wave()']), ('Skip lockstitching the wall, wave hello.', ['wave()']), ('The robots lockstitch seams, wave hello.', []), ('The big robots lockstitch seams, wave hello.', []), ('The robots quickly lockstitch seams, wave hello.', []), ('Do not just lockstitch the seam, wave hello.', ['wave()']), ('Do not now lockstitch the seam, wave hello.', ['wave()']), ('Grab the red block near the glass lockstitch bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children lockstitch hides, wave hello.', []), ('The robots do lockstitch hides, wave hello.', []), ('Do not grab the block, wave or lockstitch the wall, stand up.', [])])
def test_lockstitch_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or lockstitch the wall.', []), ('Do not merely lockstitch the wall, wave hello.', []), ('Do not simply lockstitch the wall, wave hello.', []), ('Do not solely lockstitch the wall, wave hello.', []), ('Do not grab or lockstitch the wall, wave hello.', ['wave()']), ('Do not grab the big red block or lockstitch the wall, wave hello.', ['wave()']), ('Grab the red block, neither wave nor lockstitch the wall.', ['walk_toward(target=red_block)', 'grab()']), ('Refrain from lockstitching the wall, wave hello.', ['wave()']), ('Avoid lockstitching the wall, wave hello.', ['wave()']), ('Skip lockstitching the wall, wave hello.', ['wave()']), ('The robots in the lab lockstitch seams, wave hello.', []), ('The robots that work lockstitch seams, wave hello.', []), ('The police lockstitch trays, wave hello.', []), ('The alumni lockstitch trays, wave hello.', []), ('Do not grab the big red block near the blue box or lockstitch the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly lockstitched.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently lockstitched.', ['walk_toward(target=red_block)', 'grab()']), ('Lockstitching is slow, wave hello.', ['wave()']), ('Lockstitch bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('The robots lockstitch seams, wave hello.', []), ('The big robots lockstitch seams, wave hello.', []), ('The robots quickly lockstitch seams, wave hello.', []), ('Do not just lockstitch the seam, wave hello.', ['wave()']), ('Do not now lockstitch the seam, wave hello.', ['wave()']), ('Grab the red block near the glass lockstitch bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children lockstitch hides, wave hello.', []), ('The robots do lockstitch hides, wave hello.', []), ('Do not grab the block, wave or lockstitch the wall, stand up.', []), ('The robots often lockstitch seams, wave hello.', []), ('The robots together lockstitch seams, wave hello.', [])])
def test_lockstitch_clause_boundary_and_merely_controls(text, expected):
    assert _plan(text) == expected
