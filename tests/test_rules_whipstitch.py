"""Whipstitch instruction must not plan the rest and report success.

No whitelist skill can whipstitch, so planning the rest of the instruction
would seal a successful episode for whipstitching that never happened. The
planner must return no plan instead, while negated ("do not whipstitch",
"without whipstitching", coordinated "do not grab or whipstitch"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old whipstitch bin", "my red whipstitch bin", "the freshly whipstitched red block") --
and passive descriptions ("the red block that was whipstitched", "was just
whipstitched", "that got whipstitched", "that is getting whipstitched") plan exactly as
before, and stop still wins. "Do not only whipstitch ..." stays an
instruction; "do not ever again whipstitch ..." does not. The noun
exemption never covers a subject verb phrase ("The robot whipstitches
the seam", "The robot must whipstitch the seam"), while the demonstrative form
"Grab that freshly whipstitched red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Whipstitch the seam and wave hello.', 'Whipstitching the seam, grab the red block.', 'Grab the red block, then whipstitch the seam.', 'He whipstitches the seam, wave hello.', 'Never wave, whipstitch the seam and grab the red block.', 'Whipstitch the seam, then stand up.'])
def test_whipstitch_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not whipstitch the seam, wave hello.', ['wave()']), ('Without whipstitching the seam, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never whipstitch the seam, wave hello.', ['wave()']), ('Do not ever whipstitch the seam, wave hello.', ['wave()']), ('Cannot whipstitch the seam, wave hello.', ['wave()']), ("Shouldn't whipstitch the seam, wave hello.", ['wave()']), ('Do not quickly whipstitch the seam, wave hello.', ['wave()']), ('Grab the red block near the whipstitch bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red whipstitch bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly whipstitched red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old whipstitch bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red whipstitch bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was whipstitched.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly whipstitched.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got whipstitched.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets whipstitched every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting whipstitched.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or whipstitch the seam, stand up.', ['stand_up()']), ('Do not grab the big red block or whipstitch the seam, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_whipstitch():
    assert _plan('Stop whipstitching the seam.') == ['stop()']


def test_whipstitch_review_controls():
    assert _plan('Do not only whipstitch the seam, wave hello.') == []
    assert _plan('Do not ever again whipstitch the seam, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now whipstitched.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just whipstitched.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot whipstitches the seam, wave hello.') == []
    assert _plan('The robot must whipstitch the seam, wave hello.') == []
    assert _plan('Grab that freshly whipstitched red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or whipstitch the wall.', []), ('Do not merely whipstitch the wall, wave hello.', []), ('Do not simply whipstitch the wall, wave hello.', []), ('Do not solely whipstitch the wall, wave hello.', []), ('Do not grab or whipstitch the wall, wave hello.', ['wave()']), ('Do not grab the big red block or whipstitch the wall, wave hello.', ['wave()']), ('The robots whipstitch seams, wave hello.', []), ('The big robots whipstitch seams, wave hello.', []), ('The robots quickly whipstitch seams, wave hello.', []), ('Do not just whipstitch the seam, wave hello.', ['wave()']), ('Do not now whipstitch the seam, wave hello.', ['wave()']), ('Grab the red block near the glass whipstitch bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children whipstitch hides, wave hello.', []), ('The robots do whipstitch hides, wave hello.', []), ('Do not grab the block, wave or whipstitch the wall, stand up.', [])])
def test_whipstitch_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or whipstitch the wall.', []), ('Do not merely whipstitch the wall, wave hello.', []), ('Do not simply whipstitch the wall, wave hello.', []), ('Do not solely whipstitch the wall, wave hello.', []), ('Do not grab or whipstitch the wall, wave hello.', ['wave()']), ('Do not grab the big red block or whipstitch the wall, wave hello.', ['wave()']), ('Grab the red block, neither wave nor whipstitch the wall.', ['walk_toward(target=red_block)', 'grab()']), ('Refrain from whipstitching the wall, wave hello.', ['wave()']), ('Avoid whipstitching the wall, wave hello.', ['wave()']), ('Skip whipstitching the wall, wave hello.', ['wave()']), ('The robots whipstitch seams, wave hello.', []), ('The big robots whipstitch seams, wave hello.', []), ('The robots quickly whipstitch seams, wave hello.', []), ('Do not just whipstitch the seam, wave hello.', ['wave()']), ('Do not now whipstitch the seam, wave hello.', ['wave()']), ('Grab the red block near the glass whipstitch bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children whipstitch hides, wave hello.', []), ('The robots do whipstitch hides, wave hello.', []), ('Do not grab the block, wave or whipstitch the wall, stand up.', []), ('The robots often whipstitch seams, wave hello.', []), ('The robots together whipstitch seams, wave hello.', [])])
def test_whipstitch_clause_boundary_and_merely_controls(text, expected):
    assert _plan(text) == expected


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or whipstitch the wall.', []), ('Do not merely whipstitch the wall, wave hello.', []), ('Do not simply whipstitch the wall, wave hello.', []), ('Do not solely whipstitch the wall, wave hello.', []), ('Do not grab or whipstitch the wall, wave hello.', ['wave()']), ('Do not grab the big red block or whipstitch the wall, wave hello.', ['wave()']), ('Grab the red block, neither wave nor whipstitch the wall.', ['walk_toward(target=red_block)', 'grab()']), ('Refrain from whipstitching the wall, wave hello.', ['wave()']), ('Avoid whipstitching the wall, wave hello.', ['wave()']), ('Skip whipstitching the wall, wave hello.', ['wave()']), ('The robots in the lab whipstitch seams, wave hello.', []), ('The robots that work whipstitch seams, wave hello.', []), ('The police whipstitch trays, wave hello.', []), ('The alumni whipstitch trays, wave hello.', []), ('Do not grab the big red block near the blue box or whipstitch the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly whipstitched.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently whipstitched.', ['walk_toward(target=red_block)', 'grab()']), ('Whipstitching is slow, wave hello.', ['wave()']), ('Whipstitch bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the whipstitches.', ['walk_toward(target=red_block)', 'grab()']), ('Get the interlining whipstitched, wave hello.', []), ('Do a whipstitch wave.', []), ('Do not grab and whipstitch the wall, wave hello.', ['wave()']), ('Do not under any circumstances whipstitch the wall, wave hello.', ['wave()']), ('Wh ipstitch the wall and wave hello.', []), ('Do not wh ipstitch the wall, wave hello.', ['wave()']), ('Grab the red block and use the whipstitch on it.', []), ('Grab the red block and apply the whipstitch to it.', []), ('Wave hello and pour the whipstitch on the block.', []), ('Grab the red block near the whipstitch on the table.', ['walk_toward(target=red_block)', 'grab()']), ('Whipstitch is slow, wave hello.', ['wave()']), ('Whipstitch coat is red, wave hello.', ['wave()']), ('The robots in the big red old lab whipstitch seams, wave hello.', []), ('The robots that work in the big lab whipstitch seams, wave hello.', []), ('Grab the red block whipstitched yesterday.', ['walk_toward(target=red_block)', 'grab()']), ('Get the red block whipstitched, wave hello.', []), ('Grab the red block that remains whipstitched.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that seems whipstitched.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or wave or whipstitch the wall, stand up.', ['stand_up()']), ('Do not grab, wave, or whipstitch the wall, stand up.', ['stand_up()']), ('No more whipstitching, wave hello.', ['wave()']), ('Instead of whipstitching, wave hello.', ['wave()']), ('Rather than whipstitch the wall, wave hello.', ['wave()']), ('Instead of waving, whipstitch the wall.', []), ('Whipstitch-free boards are red, wave hello.', ['wave()']), ('Whipstitching the board is slow, wave hello.', ['wave()']), ('Whipstitching seams takes time, wave hello.', ['wave()']), ('Whipstitching the board, grab the red block.', []), ('Whi-pstitch the wall and wave hello.', []), ('Grab the red block whipstitched yesterday.', ['walk_toward(target=red_block)', 'grab()']), ('Get the red block whipstitched, wave hello.', []), ('The robots whipstitch seams, wave hello.', []), ('The big robots whipstitch seams, wave hello.', []), ('The robots quickly whipstitch seams, wave hello.', []), ('Do not just whipstitch the seam, wave hello.', ['wave()']), ('Do not now whipstitch the seam, wave hello.', ['wave()']), ('Grab the red block near the glass whipstitch bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children whipstitch hides, wave hello.', []), ('The robots do whipstitch hides, wave hello.', []), ('Do not grab the block, wave or whipstitch the wall, stand up.', []), ('The robots often whipstitch seams, wave hello.', []), ('The robots together whipstitch seams, wave hello.', [])])
def test_whipstitch_clause_boundary_and_merely_controls_v2(text, expected):
    assert _plan(text) == expected
