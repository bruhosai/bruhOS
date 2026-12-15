"""Herringbone instruction must not plan the rest and report success.

No whitelist skill can herringbone, so planning the rest of the instruction
would seal a successful episode for herringboning that never happened. The
planner must return no plan instead, while negated ("do not herringbone",
"without herringboning", coordinated "do not grab or herringbone"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old herringbone bin", "my red herringbone bin", "the freshly herringboned red block") --
and passive descriptions ("the red block that was herringboned", "was just
herringboned", "that got herringboned", "that is getting herringboned") plan exactly as
before, and stop still wins. "Do not only herringbone ..." stays an
instruction; "do not ever again herringbone ..." does not. The noun
exemption never covers a subject verb phrase ("The robot herringbones
the seam", "The robot must herringbone the seam"), while the demonstrative form
"Grab that freshly herringboned red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Herringbone the seam and wave hello.', 'Herringboning the seam, grab the red block.', 'Grab the red block, then herringbone the seam.', 'He herringbones the seam, wave hello.', 'Never wave, herringbone the seam and grab the red block.', 'Herringbone the seam, then stand up.'])
def test_herringbone_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not herringbone the seam, wave hello.', ['wave()']), ('Without herringboning the seam, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never herringbone the seam, wave hello.', ['wave()']), ('Do not ever herringbone the seam, wave hello.', ['wave()']), ('Cannot herringbone the seam, wave hello.', ['wave()']), ("Shouldn't herringbone the seam, wave hello.", ['wave()']), ('Do not quickly herringbone the seam, wave hello.', ['wave()']), ('Grab the red block near the herringbone bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red herringbone bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly herringboned red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old herringbone bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red herringbone bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was herringboned.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly herringboned.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got herringboned.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets herringboned every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting herringboned.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or herringbone the seam, stand up.', ['stand_up()']), ('Do not grab the big red block or herringbone the seam, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_herringbone():
    assert _plan('Stop herringboning the seam.') == ['stop()']


def test_herringbone_review_controls():
    assert _plan('Do not only herringbone the seam, wave hello.') == []
    assert _plan('Do not ever again herringbone the seam, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now herringboned.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just herringboned.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot herringbones the seam, wave hello.') == []
    assert _plan('The robot must herringbone the seam, wave hello.') == []
    assert _plan('Grab that freshly herringboned red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or herringbone the wall.', []), ('Do not merely herringbone the wall, wave hello.', []), ('Do not simply herringbone the wall, wave hello.', []), ('Do not solely herringbone the wall, wave hello.', []), ('Do not grab or herringbone the wall, wave hello.', ['wave()']), ('Do not grab the big red block or herringbone the wall, wave hello.', ['wave()']), ('Grab the red block, neither wave nor herringbone the wall.', ['walk_toward(target=red_block)', 'grab()']), ('Refrain from herringboning the wall, wave hello.', ['wave()']), ('Avoid herringboning the wall, wave hello.', ['wave()']), ('Skip herringboning the wall, wave hello.', ['wave()']), ('The robots in the lab herringbone seams, wave hello.', []), ('The robots that work herringbone seams, wave hello.', []), ('The police herringbone trays, wave hello.', []), ('The alumni herringbone trays, wave hello.', []), ('Do not grab the big red block near the blue box or herringbone the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly herringboned.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently herringboned.', ['walk_toward(target=red_block)', 'grab()']), ('Herringboning is slow, wave hello.', ['wave()']), ('Herringbone bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the herringbones.', ['walk_toward(target=red_block)', 'grab()']), ('Get the interlining herringboned, wave hello.', []), ('Do a herringbone wave.', []), ('Do not grab and herringbone the wall, wave hello.', ['wave()']), ('Do not under any circumstances herringbone the wall, wave hello.', ['wave()']), ('He rringbone the wall and wave hello.', []), ('Do not he rringbone the wall, wave hello.', ['wave()']), ('The robots herringbone seams, wave hello.', []), ('The big robots herringbone seams, wave hello.', []), ('The robots quickly herringbone seams, wave hello.', []), ('Do not just herringbone the seam, wave hello.', ['wave()']), ('Do not now herringbone the seam, wave hello.', ['wave()']), ('Grab the red block near the glass herringbone bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children herringbone hides, wave hello.', []), ('The robots do herringbone hides, wave hello.', []), ('Do not grab the block, wave or herringbone the wall, stand up.', []), ('The robots often herringbone seams, wave hello.', []), ('The robots together herringbone seams, wave hello.', [])])
def test_herringbone_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
