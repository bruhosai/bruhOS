"""Sparge instruction must not plan the rest and report success.

No whitelist skill can sparge, so planning the rest of the instruction
would seal a successful episode for sparging that never happened. The
planner must return no plan instead, while negated ("do not sparge",
"without sparging", coordinated "do not grab or sparge"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old sparge bin", "my red sparge bin", "the freshly sparged red block") --
and passive descriptions ("the red block that was sparged", "was just
sparged", "that got sparged", "that is getting sparged") plan exactly as
before, and stop still wins. "Do not only sparge ..." stays an
instruction; "do not ever again sparge ..." does not. The noun
exemption never covers a subject verb phrase ("The robot sparges
the mash", "The robot must sparge the mash"), while the demonstrative form
"Grab that freshly sparged red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Sparge the mash and wave hello.', 'Sparging the mash, grab the red block.', 'Grab the red block, then sparge the mash.', 'He sparges the mash, wave hello.', 'Never wave, sparge the mash and grab the red block.', 'Sparge the mash, then stand up.'])
def test_sparge_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not sparge the mash, wave hello.', ['wave()']), ('Without sparging the mash, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never sparge the mash, wave hello.', ['wave()']), ('Do not ever sparge the mash, wave hello.', ['wave()']), ('Cannot sparge the mash, wave hello.', ['wave()']), ("Shouldn't sparge the mash, wave hello.", ['wave()']), ('Do not quickly sparge the mash, wave hello.', ['wave()']), ('Grab the red block near the sparge bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red sparge bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly sparged red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old sparge bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red sparge bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was sparged.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly sparged.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got sparged.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets sparged every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting sparged.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or sparge the mash, stand up.', ['stand_up()']), ('Do not grab the big red block or sparge the mash, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_sparge():
    assert _plan('Stop sparging the mash.') == ['stop()']


def test_sparge_review_controls():
    assert _plan('Do not only sparge the mash, wave hello.') == []
    assert _plan('Do not ever again sparge the mash, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now sparged.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just sparged.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot sparges the mash, wave hello.') == []
    assert _plan('The robot must sparge the mash, wave hello.') == []
    assert _plan('Grab that freshly sparged red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or sparge the wall.', []), ('Do not merely sparge the wall, wave hello.', []), ('Do not simply sparge the wall, wave hello.', []), ('Do not solely sparge the wall, wave hello.', []), ('Do not grab or sparge the wall, wave hello.', ['wave()']), ('Do not grab the big red block or sparge the wall, wave hello.', ['wave()']), ('Grab the red block, neither wave nor sparge the wall.', ['walk_toward(target=red_block)', 'grab()']), ('Refrain from sparging the wall, wave hello.', ['wave()']), ('Avoid sparging the wall, wave hello.', ['wave()']), ('Skip sparging the wall, wave hello.', ['wave()']), ('The robots sparge seams, wave hello.', []), ('The big robots sparge seams, wave hello.', []), ('The robots quickly sparge seams, wave hello.', []), ('Do not just sparge the seam, wave hello.', ['wave()']), ('Do not now sparge the seam, wave hello.', ['wave()']), ('Grab the red block near the glass sparge bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children sparge hides, wave hello.', []), ('The robots do sparge hides, wave hello.', []), ('Do not grab the block, wave or sparge the wall, stand up.', [])])
def test_sparge_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or sparge the wall.', []), ('Do not merely sparge the wall, wave hello.', []), ('Do not simply sparge the wall, wave hello.', []), ('Do not solely sparge the wall, wave hello.', []), ('Do not grab or sparge the wall, wave hello.', ['wave()']), ('Do not grab the big red block or sparge the wall, wave hello.', ['wave()']), ('Grab the red block, neither wave nor sparge the wall.', ['walk_toward(target=red_block)', 'grab()']), ('Refrain from sparging the wall, wave hello.', ['wave()']), ('Avoid sparging the wall, wave hello.', ['wave()']), ('Skip sparging the wall, wave hello.', ['wave()']), ('The robots in the lab sparge seams, wave hello.', []), ('The robots that work sparge seams, wave hello.', []), ('The police sparge trays, wave hello.', []), ('The alumni sparge trays, wave hello.', []), ('Do not grab the big red block near the blue box or sparge the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly sparged.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently sparged.', ['walk_toward(target=red_block)', 'grab()']), ('Sparging is slow, wave hello.', ['wave()']), ('Sparge bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('The robots sparge seams, wave hello.', []), ('The big robots sparge seams, wave hello.', []), ('The robots quickly sparge seams, wave hello.', []), ('Do not just sparge the seam, wave hello.', ['wave()']), ('Do not now sparge the seam, wave hello.', ['wave()']), ('Grab the red block near the glass sparge bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children sparge hides, wave hello.', []), ('The robots do sparge hides, wave hello.', []), ('Do not grab the block, wave or sparge the wall, stand up.', []), ('The robots often sparge seams, wave hello.', []), ('The robots together sparge seams, wave hello.', [])])
def test_sparge_clause_boundary_and_merely_controls(text, expected):
    assert _plan(text) == expected
