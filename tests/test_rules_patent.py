"""Patent instruction must not plan the rest and report success.

No whitelist skill can patent, so planning the rest of the instruction
would seal a successful episode for patenting that never happened. The
planner must return no plan instead, while negated ("do not patent",
"without patenting", coordinated "do not grab or patent"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old patent bin", "my red patent bin", "the freshly patented red block") --
and passive descriptions ("the red block that was patented", "was just
patented", "that got patented", "that is getting patented") plan exactly as
before, and stop still wins. "Do not only patent ..." stays an
instruction; "do not ever again patent ..." does not. The noun
exemption never covers a subject verb phrase ("The robot patents
the wire", "The robot must patent the wire"), while the demonstrative form
"Grab that freshly patented red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Patent the wire and wave hello.', 'Patenting the wire, grab the red block.', 'Grab the red block, then patent the wire.', 'He patents the wire, wave hello.', 'Never wave, patent the wire and grab the red block.', 'Patent the wire, then stand up.'])
def test_patent_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not patent the wire, wave hello.', ['wave()']), ('Without patenting the wire, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never patent the wire, wave hello.', ['wave()']), ('Do not ever patent the wire, wave hello.', ['wave()']), ('Cannot patent the wire, wave hello.', ['wave()']), ("Shouldn't patent the wire, wave hello.", ['wave()']), ('Do not quickly patent the wire, wave hello.', ['wave()']), ('Grab the red block near the patent bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red patent bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly patented red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old patent bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red patent bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was patented.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly patented.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got patented.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets patented every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting patented.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or patent the wire, stand up.', ['stand_up()']), ('Do not grab the big red block or patent the wire, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_patent():
    assert _plan('Stop patenting the wire.') == ['stop()']


def test_patent_review_controls():
    assert _plan('Do not only patent the wire, wave hello.') == []
    assert _plan('Do not ever again patent the wire, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now patented.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just patented.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot patents the wire, wave hello.') == []
    assert _plan('The robot must patent the wire, wave hello.') == []
    assert _plan('Grab that freshly patented red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or patent the wall.', []), ('Do not merely patent the wall, wave hello.', []), ('Do not simply patent the wall, wave hello.', []), ('Do not solely patent the wall, wave hello.', []), ('Do not grab or patent the wall, wave hello.', ['wave()']), ('Do not grab the big red block or patent the wall, wave hello.', ['wave()']), ('Grab the red block, neither wave nor patent the wall.', ['walk_toward(target=red_block)', 'grab()']), ('Refrain from patenting the wall, wave hello.', ['wave()']), ('Avoid patenting the wall, wave hello.', ['wave()']), ('Skip patenting the wall, wave hello.', ['wave()']), ('The robots in the lab patent seams, wave hello.', []), ('The robots that work patent seams, wave hello.', []), ('The police patent trays, wave hello.', []), ('The alumni patent trays, wave hello.', []), ('Do not grab the big red block near the blue box or patent the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly patented.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently patented.', ['walk_toward(target=red_block)', 'grab()']), ('Patenting is slow, wave hello.', ['wave()']), ('Patent bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the patents.', ['walk_toward(target=red_block)', 'grab()']), ('Get the interlining patented, wave hello.', []), ('Do a patent wave.', []), ('Do not grab and patent the wall, wave hello.', ['wave()']), ('Do not under any circumstances patent the wall, wave hello.', ['wave()']), ('Pa tent the wall and wave hello.', []), ('Do not pa tent the wall, wave hello.', ['wave()']), ('Grab the red block and use the patent on it.', []), ('Grab the red block and apply the patent to it.', []), ('Wave hello and pour the patent on the block.', []), ('Grab the red block near the patent on the table.', ['walk_toward(target=red_block)', 'grab()']), ('The robots patent seams, wave hello.', []), ('The big robots patent seams, wave hello.', []), ('The robots quickly patent seams, wave hello.', []), ('Do not just patent the seam, wave hello.', ['wave()']), ('Do not now patent the seam, wave hello.', ['wave()']), ('Grab the red block near the glass patent bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children patent hides, wave hello.', []), ('The robots do patent hides, wave hello.', []), ('Do not grab the block, wave or patent the wall, stand up.', []), ('The robots often patent seams, wave hello.', []), ('The robots together patent seams, wave hello.', [])])
def test_patent_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
