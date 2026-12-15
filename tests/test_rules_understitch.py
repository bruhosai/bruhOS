"""Understitch instruction must not plan the rest and report success.

No whitelist skill can understitch, so planning the rest of the instruction
would seal a successful episode for understitching that never happened. The
planner must return no plan instead, while negated ("do not understitch",
"without understitching", coordinated "do not grab or understitch"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old understitch bin", "my red understitch bin", "the freshly understitched red block") --
and passive descriptions ("the red block that was understitched", "was just
understitched", "that got understitched", "that is getting understitched") plan exactly as
before, and stop still wins. "Do not only understitch ..." stays an
instruction; "do not ever again understitch ..." does not. The noun
exemption never covers a subject verb phrase ("The robot understitches
the seam", "The robot must understitch the seam"), while the demonstrative form
"Grab that freshly understitched red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Understitch the seam and wave hello.', 'Understitching the seam, grab the red block.', 'Grab the red block, then understitch the seam.', 'He understitches the seam, wave hello.', 'Never wave, understitch the seam and grab the red block.', 'Understitch the seam, then stand up.'])
def test_understitch_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not understitch the seam, wave hello.', ['wave()']), ('Without understitching the seam, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never understitch the seam, wave hello.', ['wave()']), ('Do not ever understitch the seam, wave hello.', ['wave()']), ('Cannot understitch the seam, wave hello.', ['wave()']), ("Shouldn't understitch the seam, wave hello.", ['wave()']), ('Do not quickly understitch the seam, wave hello.', ['wave()']), ('Grab the red block near the understitch bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red understitch bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly understitched red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old understitch bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red understitch bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was understitched.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly understitched.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got understitched.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets understitched every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting understitched.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or understitch the seam, stand up.', ['stand_up()']), ('Do not grab the big red block or understitch the seam, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_understitch():
    assert _plan('Stop understitching the seam.') == ['stop()']


def test_understitch_review_controls():
    assert _plan('Do not only understitch the seam, wave hello.') == []
    assert _plan('Do not ever again understitch the seam, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now understitched.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just understitched.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot understitches the seam, wave hello.') == []
    assert _plan('The robot must understitch the seam, wave hello.') == []
    assert _plan('Grab that freshly understitched red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or understitch the wall.', []), ('Do not merely understitch the wall, wave hello.', []), ('Do not simply understitch the wall, wave hello.', []), ('Do not solely understitch the wall, wave hello.', []), ('Do not grab or understitch the wall, wave hello.', ['wave()']), ('Do not grab the big red block or understitch the wall, wave hello.', ['wave()']), ('Grab the red block, neither wave nor understitch the wall.', ['walk_toward(target=red_block)', 'grab()']), ('Refrain from understitching the wall, wave hello.', ['wave()']), ('Avoid understitching the wall, wave hello.', ['wave()']), ('Skip understitching the wall, wave hello.', ['wave()']), ('The robots in the lab understitch seams, wave hello.', []), ('The robots that work understitch seams, wave hello.', []), ('The police understitch trays, wave hello.', []), ('The alumni understitch trays, wave hello.', []), ('Do not grab the big red block near the blue box or understitch the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly understitched.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently understitched.', ['walk_toward(target=red_block)', 'grab()']), ('Understitching is slow, wave hello.', ['wave()']), ('Understitch bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the understitches.', ['walk_toward(target=red_block)', 'grab()']), ('Get the interlining understitched, wave hello.', []), ('Do a understitch wave.', []), ('Do not grab and understitch the wall, wave hello.', ['wave()']), ('Do not under any circumstances understitch the wall, wave hello.', ['wave()']), ('Un derstitch the wall and wave hello.', []), ('Do not un derstitch the wall, wave hello.', ['wave()']), ('The robots understitch seams, wave hello.', []), ('The big robots understitch seams, wave hello.', []), ('The robots quickly understitch seams, wave hello.', []), ('Do not just understitch the seam, wave hello.', ['wave()']), ('Do not now understitch the seam, wave hello.', ['wave()']), ('Grab the red block near the glass understitch bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children understitch hides, wave hello.', []), ('The robots do understitch hides, wave hello.', []), ('Do not grab the block, wave or understitch the wall, stand up.', []), ('The robots often understitch seams, wave hello.', []), ('The robots together understitch seams, wave hello.', [])])
def test_understitch_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
