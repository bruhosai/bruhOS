"""Chaptalize instruction must not plan the rest and report success.

No whitelist skill can chaptalize, so planning the rest of the instruction
would seal a successful episode for chaptalizing that never happened. The
planner must return no plan instead, while negated ("do not chaptalize",
"without chaptalizing", coordinated "do not grab or chaptalize"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old chaptalize bin", "my red chaptalize bin", "the freshly chaptalized red block") --
and passive descriptions ("the red block that was chaptalized", "was just
chaptalized", "that got chaptalized", "that is getting chaptalized") plan exactly as
before, and stop still wins. "Do not only chaptalize ..." stays an
instruction; "do not ever again chaptalize ..." does not. The noun
exemption never covers a subject verb phrase ("The robot chaptalizes
the must", "The robot must chaptalize the must"), while the demonstrative form
"Grab that freshly chaptalized red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Chaptalize the must and wave hello.', 'Chaptalizing the must, grab the red block.', 'Grab the red block, then chaptalize the must.', 'He chaptalizes the must, wave hello.', 'Never wave, chaptalize the must and grab the red block.', 'Chaptalize the must, then stand up.'])
def test_chaptalize_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not chaptalize the must, wave hello.', ['wave()']), ('Without chaptalizing the must, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never chaptalize the must, wave hello.', ['wave()']), ('Do not ever chaptalize the must, wave hello.', ['wave()']), ('Cannot chaptalize the must, wave hello.', ['wave()']), ("Shouldn't chaptalize the must, wave hello.", ['wave()']), ('Do not quickly chaptalize the must, wave hello.', ['wave()']), ('Grab the red block near the chaptalize bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red chaptalize bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly chaptalized red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old chaptalize bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red chaptalize bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was chaptalized.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly chaptalized.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got chaptalized.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets chaptalized every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting chaptalized.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or chaptalize the must, stand up.', ['stand_up()']), ('Do not grab the big red block or chaptalize the must, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_chaptalize():
    assert _plan('Stop chaptalizing the must.') == ['stop()']


def test_chaptalize_review_controls():
    assert _plan('Do not only chaptalize the must, wave hello.') == []
    assert _plan('Do not ever again chaptalize the must, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now chaptalized.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just chaptalized.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot chaptalizes the must, wave hello.') == []
    assert _plan('The robot must chaptalize the must, wave hello.') == []
    assert _plan('Grab that freshly chaptalized red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or chaptalize the wall.', []), ('Do not merely chaptalize the wall, wave hello.', []), ('Do not simply chaptalize the wall, wave hello.', []), ('Do not solely chaptalize the wall, wave hello.', []), ('Do not grab or chaptalize the wall, wave hello.', ['wave()']), ('Do not grab the big red block or chaptalize the wall, wave hello.', ['wave()']), ('Grab the red block, neither wave nor chaptalize the wall.', ['walk_toward(target=red_block)', 'grab()']), ('Refrain from chaptalizing the wall, wave hello.', ['wave()']), ('Avoid chaptalizing the wall, wave hello.', ['wave()']), ('Skip chaptalizing the wall, wave hello.', ['wave()']), ('The robots chaptalize seams, wave hello.', []), ('The big robots chaptalize seams, wave hello.', []), ('The robots quickly chaptalize seams, wave hello.', []), ('Do not just chaptalize the seam, wave hello.', ['wave()']), ('Do not now chaptalize the seam, wave hello.', ['wave()']), ('Grab the red block near the glass chaptalize bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children chaptalize hides, wave hello.', []), ('The robots do chaptalize hides, wave hello.', []), ('Do not grab the block, wave or chaptalize the wall, stand up.', [])])
def test_chaptalize_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or chaptalize the wall.', []), ('Do not merely chaptalize the wall, wave hello.', []), ('Do not simply chaptalize the wall, wave hello.', []), ('Do not solely chaptalize the wall, wave hello.', []), ('Do not grab or chaptalize the wall, wave hello.', ['wave()']), ('Do not grab the big red block or chaptalize the wall, wave hello.', ['wave()']), ('Grab the red block, neither wave nor chaptalize the wall.', ['walk_toward(target=red_block)', 'grab()']), ('Refrain from chaptalizing the wall, wave hello.', ['wave()']), ('Avoid chaptalizing the wall, wave hello.', ['wave()']), ('Skip chaptalizing the wall, wave hello.', ['wave()']), ('The robots in the lab chaptalize seams, wave hello.', []), ('The robots that work chaptalize seams, wave hello.', []), ('The police chaptalize trays, wave hello.', []), ('The alumni chaptalize trays, wave hello.', []), ('Do not grab the big red block near the blue box or chaptalize the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly chaptalized.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently chaptalized.', ['walk_toward(target=red_block)', 'grab()']), ('Chaptalizing is slow, wave hello.', ['wave()']), ('Chaptalize bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('The robots chaptalize seams, wave hello.', []), ('The big robots chaptalize seams, wave hello.', []), ('The robots quickly chaptalize seams, wave hello.', []), ('Do not just chaptalize the seam, wave hello.', ['wave()']), ('Do not now chaptalize the seam, wave hello.', ['wave()']), ('Grab the red block near the glass chaptalize bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children chaptalize hides, wave hello.', []), ('The robots do chaptalize hides, wave hello.', []), ('Do not grab the block, wave or chaptalize the wall, stand up.', []), ('The robots often chaptalize seams, wave hello.', []), ('The robots together chaptalize seams, wave hello.', [])])
def test_chaptalize_clause_boundary_and_merely_controls(text, expected):
    assert _plan(text) == expected
