"""Niello instruction must not plan the rest and report success.

No whitelist skill can niello, so planning the rest of the instruction
would seal a successful episode for nielloing that never happened. The
planner must return no plan instead, while negated ("do not niello",
"without nielloing", coordinated "do not grab or niello"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old niello bin", "my red niello bin", "the freshly nielloed red block") --
and passive descriptions ("the red block that was nielloed", "was just
nielloed", "that got nielloed", "that is getting nielloed") plan exactly as
before, and stop still wins. "Do not only niello ..." stays an
instruction; "do not ever again niello ..." does not. The noun
exemption never covers a subject verb phrase ("The robot niellos
the plate", "The robot must niello the plate"), while the demonstrative form
"Grab that freshly nielloed red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Niello the plate and wave hello.', 'Nielloing the plate, grab the red block.', 'Grab the red block, then niello the plate.', 'He niellos the plate, wave hello.', 'Never wave, niello the plate and grab the red block.', 'Niello the plate, then stand up.'])
def test_niello_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not niello the plate, wave hello.', ['wave()']), ('Without nielloing the plate, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never niello the plate, wave hello.', ['wave()']), ('Do not ever niello the plate, wave hello.', ['wave()']), ('Cannot niello the plate, wave hello.', ['wave()']), ("Shouldn't niello the plate, wave hello.", ['wave()']), ('Do not quickly niello the plate, wave hello.', ['wave()']), ('Grab the red block near the niello bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red niello bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly nielloed red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old niello bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red niello bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was nielloed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly nielloed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got nielloed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets nielloed every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting nielloed.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or niello the plate, stand up.', ['stand_up()']), ('Do not grab the big red block or niello the plate, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_niello():
    assert _plan('Stop nielloing the plate.') == ['stop()']


def test_niello_review_controls():
    assert _plan('Do not only niello the plate, wave hello.') == []
    assert _plan('Do not ever again niello the plate, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now nielloed.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just nielloed.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot niellos the plate, wave hello.') == []
    assert _plan('The robot must niello the plate, wave hello.') == []
    assert _plan('Grab that freshly nielloed red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or niello the wall.', []), ('Do not merely niello the wall, wave hello.', []), ('Do not simply niello the wall, wave hello.', []), ('Do not solely niello the wall, wave hello.', []), ('Do not grab or niello the wall, wave hello.', ['wave()']), ('Do not grab the big red block or niello the wall, wave hello.', ['wave()']), ('The robots niello seams, wave hello.', []), ('The big robots niello seams, wave hello.', []), ('The robots quickly niello seams, wave hello.', []), ('Do not just niello the seam, wave hello.', ['wave()']), ('Do not now niello the seam, wave hello.', ['wave()']), ('Grab the red block near the glass niello bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children niello hides, wave hello.', []), ('The robots do niello hides, wave hello.', []), ('Do not grab the block, wave or niello the wall, stand up.', [])])
def test_niello_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or niello the wall.', []), ('Do not merely niello the wall, wave hello.', []), ('Do not simply niello the wall, wave hello.', []), ('Do not solely niello the wall, wave hello.', []), ('Do not grab or niello the wall, wave hello.', ['wave()']), ('Do not grab the big red block or niello the wall, wave hello.', ['wave()']), ('Grab the red block, neither wave nor niello the wall.', ['walk_toward(target=red_block)', 'grab()']), ('Refrain from nielloing the wall, wave hello.', ['wave()']), ('Avoid nielloing the wall, wave hello.', ['wave()']), ('Skip nielloing the wall, wave hello.', ['wave()']), ('The robots niello seams, wave hello.', []), ('The big robots niello seams, wave hello.', []), ('The robots quickly niello seams, wave hello.', []), ('Do not just niello the seam, wave hello.', ['wave()']), ('Do not now niello the seam, wave hello.', ['wave()']), ('Grab the red block near the glass niello bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children niello hides, wave hello.', []), ('The robots do niello hides, wave hello.', []), ('Do not grab the block, wave or niello the wall, stand up.', []), ('The robots often niello seams, wave hello.', []), ('The robots together niello seams, wave hello.', [])])
def test_niello_clause_boundary_and_merely_controls(text, expected):
    assert _plan(text) == expected


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or niello the wall.', []), ('Do not merely niello the wall, wave hello.', []), ('Do not simply niello the wall, wave hello.', []), ('Do not solely niello the wall, wave hello.', []), ('Do not grab or niello the wall, wave hello.', ['wave()']), ('Do not grab the big red block or niello the wall, wave hello.', ['wave()']), ('Grab the red block, neither wave nor niello the wall.', ['walk_toward(target=red_block)', 'grab()']), ('Refrain from nielloing the wall, wave hello.', ['wave()']), ('Avoid nielloing the wall, wave hello.', ['wave()']), ('Skip nielloing the wall, wave hello.', ['wave()']), ('The robots in the lab niello seams, wave hello.', []), ('The robots that work niello seams, wave hello.', []), ('The police niello trays, wave hello.', []), ('The alumni niello trays, wave hello.', []), ('Do not grab the big red block near the blue box or niello the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly nielloed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently nielloed.', ['walk_toward(target=red_block)', 'grab()']), ('Nielloing is slow, wave hello.', ['wave()']), ('Niello bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the niellos.', ['walk_toward(target=red_block)', 'grab()']), ('Get the interlining nielloed, wave hello.', []), ('Do a niello wave.', []), ('Do not grab and niello the wall, wave hello.', ['wave()']), ('Do not under any circumstances niello the wall, wave hello.', ['wave()']), ('Ni ello the wall and wave hello.', []), ('Do not ni ello the wall, wave hello.', ['wave()']), ('Grab the red block and use the niello on it.', []), ('Grab the red block and apply the niello to it.', []), ('Wave hello and pour the niello on the block.', []), ('Grab the red block near the niello on the table.', ['walk_toward(target=red_block)', 'grab()']), ('Niello is slow, wave hello.', ['wave()']), ('Niello coat is red, wave hello.', ['wave()']), ('The robots in the big red old lab niello seams, wave hello.', []), ('The robots that work in the big lab niello seams, wave hello.', []), ('Grab the red block nielloed yesterday.', ['walk_toward(target=red_block)', 'grab()']), ('Get the red block nielloed, wave hello.', []), ('Grab the red block that remains nielloed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that seems nielloed.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or wave or niello the wall, stand up.', ['stand_up()']), ('Do not grab, wave, or niello the wall, stand up.', ['stand_up()']), ('No more nielloing, wave hello.', ['wave()']), ('Instead of nielloing, wave hello.', ['wave()']), ('Rather than niello the wall, wave hello.', ['wave()']), ('Instead of waving, niello the wall.', []), ('Niello-free boards are red, wave hello.', ['wave()']), ('The robots niello seams, wave hello.', []), ('The big robots niello seams, wave hello.', []), ('The robots quickly niello seams, wave hello.', []), ('Do not just niello the seam, wave hello.', ['wave()']), ('Do not now niello the seam, wave hello.', ['wave()']), ('Grab the red block near the glass niello bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children niello hides, wave hello.', []), ('The robots do niello hides, wave hello.', []), ('Do not grab the block, wave or niello the wall, stand up.', []), ('The robots often niello seams, wave hello.', []), ('The robots together niello seams, wave hello.', [])])
def test_niello_clause_boundary_and_merely_controls_v2(text, expected):
    assert _plan(text) == expected
