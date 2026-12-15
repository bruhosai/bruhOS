"""Cyanotype instruction must not plan the rest and report success.

No whitelist skill can cyanotype, so planning the rest of the instruction
would seal a successful episode for cyanotyping that never happened. The
planner must return no plan instead, while negated ("do not cyanotype",
"without cyanotyping", coordinated "do not grab or cyanotype"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old cyanotype bin", "my red cyanotype bin", "the freshly cyanotyped red block") --
and passive descriptions ("the red block that was cyanotyped", "was just
cyanotyped", "that got cyanotyped", "that is getting cyanotyped") plan exactly as
before, and stop still wins. "Do not only cyanotype ..." stays an
instruction; "do not ever again cyanotype ..." does not. The noun
exemption never covers a subject verb phrase ("The robot cyanotypes
the sheet", "The robot must cyanotype the sheet"), while the demonstrative form
"Grab that freshly cyanotyped red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Cyanotype the sheet and wave hello.', 'Cyanotyping the sheet, grab the red block.', 'Grab the red block, then cyanotype the sheet.', 'He cyanotypes the sheet, wave hello.', 'Never wave, cyanotype the sheet and grab the red block.', 'Cyanotype the sheet, then stand up.'])
def test_cyanotype_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not cyanotype the sheet, wave hello.', ['wave()']), ('Without cyanotyping the sheet, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never cyanotype the sheet, wave hello.', ['wave()']), ('Do not ever cyanotype the sheet, wave hello.', ['wave()']), ('Cannot cyanotype the sheet, wave hello.', ['wave()']), ("Shouldn't cyanotype the sheet, wave hello.", ['wave()']), ('Do not quickly cyanotype the sheet, wave hello.', ['wave()']), ('Grab the red block near the cyanotype bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red cyanotype bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly cyanotyped red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old cyanotype bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red cyanotype bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was cyanotyped.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly cyanotyped.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got cyanotyped.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets cyanotyped every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting cyanotyped.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or cyanotype the sheet, stand up.', ['stand_up()']), ('Do not grab the big red block or cyanotype the sheet, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_cyanotype():
    assert _plan('Stop cyanotyping the sheet.') == ['stop()']


def test_cyanotype_review_controls():
    assert _plan('Do not only cyanotype the sheet, wave hello.') == []
    assert _plan('Do not ever again cyanotype the sheet, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now cyanotyped.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just cyanotyped.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot cyanotypes the sheet, wave hello.') == []
    assert _plan('The robot must cyanotype the sheet, wave hello.') == []
    assert _plan('Grab that freshly cyanotyped red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or cyanotype the wall.', []), ('Do not merely cyanotype the wall, wave hello.', []), ('Do not simply cyanotype the wall, wave hello.', []), ('Do not solely cyanotype the wall, wave hello.', []), ('Do not grab or cyanotype the wall, wave hello.', ['wave()']), ('Do not grab the big red block or cyanotype the wall, wave hello.', ['wave()']), ('Grab the red block, neither wave nor cyanotype the wall.', ['walk_toward(target=red_block)', 'grab()']), ('Refrain from cyanotyping the wall, wave hello.', ['wave()']), ('Avoid cyanotyping the wall, wave hello.', ['wave()']), ('Skip cyanotyping the wall, wave hello.', ['wave()']), ('The robots in the lab cyanotype seams, wave hello.', []), ('The robots that work cyanotype seams, wave hello.', []), ('The police cyanotype trays, wave hello.', []), ('The alumni cyanotype trays, wave hello.', []), ('Do not grab the big red block near the blue box or cyanotype the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly cyanotyped.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently cyanotyped.', ['walk_toward(target=red_block)', 'grab()']), ('Cyanotyping is slow, wave hello.', ['wave()']), ('Cyanotype bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the cyanotypes.', ['walk_toward(target=red_block)', 'grab()']), ('Get the interlining cyanotyped, wave hello.', []), ('Do a cyanotype wave.', []), ('Do not grab and cyanotype the wall, wave hello.', ['wave()']), ('Do not under any circumstances cyanotype the wall, wave hello.', ['wave()']), ('Cy anotype the wall and wave hello.', []), ('Do not cy anotype the wall, wave hello.', ['wave()']), ('Grab the red block and use the cyanotype on it.', []), ('Grab the red block and apply the cyanotype to it.', []), ('Wave hello and pour the cyanotype on the block.', []), ('Grab the red block near the cyanotype on the table.', ['walk_toward(target=red_block)', 'grab()']), ('The robots cyanotype seams, wave hello.', []), ('The big robots cyanotype seams, wave hello.', []), ('The robots quickly cyanotype seams, wave hello.', []), ('Do not just cyanotype the seam, wave hello.', ['wave()']), ('Do not now cyanotype the seam, wave hello.', ['wave()']), ('Grab the red block near the glass cyanotype bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children cyanotype hides, wave hello.', []), ('The robots do cyanotype hides, wave hello.', []), ('Do not grab the block, wave or cyanotype the wall, stand up.', []), ('The robots often cyanotype seams, wave hello.', []), ('The robots together cyanotype seams, wave hello.', [])])
def test_cyanotype_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
