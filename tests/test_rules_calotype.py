"""Calotype instruction must not plan the rest and report success.

No whitelist skill can calotype, so planning the rest of the instruction
would seal a successful episode for calotyping that never happened. The
planner must return no plan instead, while negated ("do not calotype",
"without calotyping", coordinated "do not grab or calotype"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old calotype bin", "my red calotype bin", "the freshly calotyped red block") --
and passive descriptions ("the red block that was calotyped", "was just
calotyped", "that got calotyped", "that is getting calotyped") plan exactly as
before, and stop still wins. "Do not only calotype ..." stays an
instruction; "do not ever again calotype ..." does not. The noun
exemption never covers a subject verb phrase ("The robot calotypes
the plate", "The robot must calotype the plate"), while the demonstrative form
"Grab that freshly calotyped red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Calotype the plate and wave hello.', 'Calotyping the plate, grab the red block.', 'Grab the red block, then calotype the plate.', 'He calotypes the plate, wave hello.', 'Never wave, calotype the plate and grab the red block.', 'Calotype the plate, then stand up.'])
def test_calotype_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not calotype the plate, wave hello.', ['wave()']), ('Without calotyping the plate, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never calotype the plate, wave hello.', ['wave()']), ('Do not ever calotype the plate, wave hello.', ['wave()']), ('Cannot calotype the plate, wave hello.', ['wave()']), ("Shouldn't calotype the plate, wave hello.", ['wave()']), ('Do not quickly calotype the plate, wave hello.', ['wave()']), ('Grab the red block near the calotype bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red calotype bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly calotyped red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old calotype bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red calotype bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was calotyped.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly calotyped.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got calotyped.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets calotyped every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting calotyped.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or calotype the plate, stand up.', ['stand_up()']), ('Do not grab the big red block or calotype the plate, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_calotype():
    assert _plan('Stop calotyping the plate.') == ['stop()']


def test_calotype_review_controls():
    assert _plan('Do not only calotype the plate, wave hello.') == []
    assert _plan('Do not ever again calotype the plate, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now calotyped.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just calotyped.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot calotypes the plate, wave hello.') == []
    assert _plan('The robot must calotype the plate, wave hello.') == []
    assert _plan('Grab that freshly calotyped red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or calotype the wall.', []), ('Do not merely calotype the wall, wave hello.', []), ('Do not simply calotype the wall, wave hello.', []), ('Do not solely calotype the wall, wave hello.', []), ('Grab the red block, neither wave nor calotype the wall.', ['wave()']), ('Refrain from calotyping the wall, wave hello.', ['wave()']), ('Avoid calotyping the wall, wave hello.', ['wave()']), ('Skip calotyping the wall, wave hello.', ['wave()']), ('The robots in the lab calotype seams, wave hello.', []), ('The robots that work calotype seams, wave hello.', []), ('The police calotype trays, wave hello.', []), ('The alumni calotype trays, wave hello.', []), ('Do not grab the big red block near the blue box or calotype the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly calotyped.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently calotyped.', ['walk_toward(target=red_block)', 'grab()']), ('Calotyping is slow, wave hello.', ['wave()']), ('Calotype bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('The robots calotype seams, wave hello.', []), ('The big robots calotype seams, wave hello.', []), ('The robots quickly calotype seams, wave hello.', []), ('Do not just calotype the seam, wave hello.', ['wave()']), ('Do not now calotype the seam, wave hello.', ['wave()']), ('Grab the red block near the glass calotype bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children calotype hides, wave hello.', []), ('The robots do calotype hides, wave hello.', []), ('Do not grab the block, wave or calotype the wall, stand up.', []), ('The robots often calotype seams, wave hello.', []), ('The robots together calotype seams, wave hello.', []), ('Grab the red block near the calotypes.', ['walk_toward(target=red_block)', 'grab()']), ('Get the interlining calotyped, wave hello.', []), ('Do a calotype wave.', []), ('Do not grab and calotype the wall, wave hello.', ['wave()']), ('Do not under any circumstances calotype the wall, wave hello.', ['wave()']), ('Ca lotype the wall and wave hello.', []), ('Do not ca lotype the wall, wave hello.', ['wave()']), ('Grab the red block and use the calotype on it.', []), ('Grab the red block and apply the calotype to it.', []), ('Wave hello and pour the calotype on the block.', []), ('Grab the red block near the calotype on the table.', ['walk_toward(target=red_block)', 'grab()']), ('Calotype is slow, wave hello.', ['wave()']), ('Calotype coat is red, wave hello.', ['wave()']), ('The robots in the big red old lab calotype seams, wave hello.', []), ('The robots that work in the big lab calotype seams, wave hello.', []), ('Grab the red block calotyped yesterday.', ['walk_toward(target=red_block)', 'grab()']), ('Get the red block calotyped, wave hello.', []), ('Grab the red block that remains calotyped.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that seems calotyped.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or wave or calotype the wall, stand up.', ['stand_up()']), ('Do not grab, wave, or calotype the wall, stand up.', ['stand_up()']), ('No more calotyping, wave hello.', ['wave()']), ('Instead of calotyping, wave hello.', ['wave()']), ('Rather than calotype the wall, wave hello.', ['wave()']), ('Instead of waving, calotype the wall.', []), ('Calotype-free boards are red, wave hello.', ['wave()']), ('Calotyping the board is slow, wave hello.', ['wave()']), ('Calotyping seams takes time, wave hello.', ['wave()']), ('Calotyping the board, grab the red block.', []), ('Cal-otype the wall and wave hello.', []), ('Do a calotype.', []), ('Make a calotype.', []), ('Perform a calotype.', []), ('Give it a calotype.', []), ('Do a calotype on the seam, wave hello.', []), ('Do a quick calotype, wave hello.', []), ('Do not do a calotype, wave hello.', ['wave()']), ('Never give it a calotype, wave hello.', ['wave()']), ('Grab the calotype bin.', ['walk_toward(target=box)', 'grab()']), ('Make a calotype bin, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('The robot calotype pots, wave hello.', []), ('The robot calotype cloth, wave hello.', []), ('The big robot calotype pots, wave hello.', []), ('It calotype pots, wave hello.', []), ('The red calotype pots are red, wave hello.', ['wave()']), ('The calotype pots are red, wave hello.', ['wave()']), ('The robot calotype bin is red, wave hello.', ['wave()']), ('Do not grab or wave hello or calotype the wall, stand up.', ['stand_up()']), ('Do not grab or kick the ball or calotype the wall, stand up.', ['stand_up()']), ('Do not grab, wave hello, or calotype the wall, stand up.', ['stand_up()']), ('Do not grab, kick the ball, or calotype the wall, stand up.', ['stand_up()']), ('Do not grab or wave hello, calotype the wall.', [])])
def test_calotype_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
