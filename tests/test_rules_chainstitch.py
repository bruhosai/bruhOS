"""Chainstitch instruction must not plan the rest and report success.

No whitelist skill can chainstitch, so planning the rest of the instruction
would seal a successful episode for chainstitching that never happened. The
planner must return no plan instead, while negated ("do not chainstitch",
"without chainstitching", coordinated "do not grab or chainstitch"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old chainstitch bin", "my red chainstitch bin", "the freshly chainstitched red block") --
and passive descriptions ("the red block that was chainstitched", "was just
chainstitched", "that got chainstitched", "that is getting chainstitched") plan exactly as
before, and stop still wins. "Do not only chainstitch ..." stays an
instruction; "do not ever again chainstitch ..." does not. The noun
exemption never covers a subject verb phrase ("The robot chainstitches
the seam", "The robot must chainstitch the seam"), while the demonstrative form
"Grab that freshly chainstitched red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Chainstitch the seam and wave hello.', 'Chainstitching the seam, grab the red block.', 'Grab the red block, then chainstitch the seam.', 'He chainstitches the seam, wave hello.', 'Never wave, chainstitch the seam and grab the red block.', 'Chainstitch the seam, then stand up.'])
def test_chainstitch_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not chainstitch the seam, wave hello.', ['wave()']), ('Without chainstitching the seam, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never chainstitch the seam, wave hello.', ['wave()']), ('Do not ever chainstitch the seam, wave hello.', ['wave()']), ('Cannot chainstitch the seam, wave hello.', ['wave()']), ("Shouldn't chainstitch the seam, wave hello.", ['wave()']), ('Do not quickly chainstitch the seam, wave hello.', ['wave()']), ('Grab the red block near the chainstitch bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red chainstitch bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly chainstitched red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old chainstitch bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red chainstitch bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was chainstitched.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly chainstitched.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got chainstitched.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets chainstitched every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting chainstitched.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or chainstitch the seam, stand up.', ['stand_up()']), ('Do not grab the big red block or chainstitch the seam, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_chainstitch():
    assert _plan('Stop chainstitching the seam.') == ['stop()']


def test_chainstitch_review_controls():
    assert _plan('Do not only chainstitch the seam, wave hello.') == []
    assert _plan('Do not ever again chainstitch the seam, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now chainstitched.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just chainstitched.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot chainstitches the seam, wave hello.') == []
    assert _plan('The robot must chainstitch the seam, wave hello.') == []
    assert _plan('Grab that freshly chainstitched red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or chainstitch the wall.', []), ('Do not merely chainstitch the wall, wave hello.', []), ('Do not simply chainstitch the wall, wave hello.', []), ('Do not solely chainstitch the wall, wave hello.', []), ('Do not grab or chainstitch the wall, wave hello.', ['wave()']), ('Do not grab the big red block or chainstitch the wall, wave hello.', ['wave()']), ('Grab the red block, neither wave nor chainstitch the wall.', ['walk_toward(target=red_block)', 'grab()']), ('Refrain from chainstitching the wall, wave hello.', ['wave()']), ('Avoid chainstitching the wall, wave hello.', ['wave()']), ('Skip chainstitching the wall, wave hello.', ['wave()']), ('The robots chainstitch seams, wave hello.', []), ('The big robots chainstitch seams, wave hello.', []), ('The robots quickly chainstitch seams, wave hello.', []), ('Do not just chainstitch the seam, wave hello.', ['wave()']), ('Do not now chainstitch the seam, wave hello.', ['wave()']), ('Grab the red block near the glass chainstitch bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children chainstitch hides, wave hello.', []), ('The robots do chainstitch hides, wave hello.', []), ('Do not grab the block, wave or chainstitch the wall, stand up.', [])])
def test_chainstitch_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or chainstitch the wall.', []), ('Do not merely chainstitch the wall, wave hello.', []), ('Do not simply chainstitch the wall, wave hello.', []), ('Do not solely chainstitch the wall, wave hello.', []), ('Do not grab or chainstitch the wall, wave hello.', ['wave()']), ('Do not grab the big red block or chainstitch the wall, wave hello.', ['wave()']), ('Grab the red block, neither wave nor chainstitch the wall.', ['walk_toward(target=red_block)', 'grab()']), ('Refrain from chainstitching the wall, wave hello.', ['wave()']), ('Avoid chainstitching the wall, wave hello.', ['wave()']), ('Skip chainstitching the wall, wave hello.', ['wave()']), ('The robots in the lab chainstitch seams, wave hello.', []), ('The robots that work chainstitch seams, wave hello.', []), ('The police chainstitch trays, wave hello.', []), ('The alumni chainstitch trays, wave hello.', []), ('Do not grab the big red block near the blue box or chainstitch the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly chainstitched.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently chainstitched.', ['walk_toward(target=red_block)', 'grab()']), ('Chainstitching is slow, wave hello.', ['wave()']), ('Chainstitch bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('The robots chainstitch seams, wave hello.', []), ('The big robots chainstitch seams, wave hello.', []), ('The robots quickly chainstitch seams, wave hello.', []), ('Do not just chainstitch the seam, wave hello.', ['wave()']), ('Do not now chainstitch the seam, wave hello.', ['wave()']), ('Grab the red block near the glass chainstitch bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children chainstitch hides, wave hello.', []), ('The robots do chainstitch hides, wave hello.', []), ('Do not grab the block, wave or chainstitch the wall, stand up.', []), ('The robots often chainstitch seams, wave hello.', []), ('The robots together chainstitch seams, wave hello.', [])])
def test_chainstitch_clause_boundary_and_merely_controls(text, expected):
    assert _plan(text) == expected
