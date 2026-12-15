"""Gumprint instruction must not plan the rest and report success.

No whitelist skill can gumprint, so planning the rest of the instruction
would seal a successful episode for gumprinting that never happened. The
planner must return no plan instead, while negated ("do not gumprint",
"without gumprinting", coordinated "do not grab or gumprint"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old gumprint bin", "my red gumprint bin", "the freshly gumprinted red block") --
and passive descriptions ("the red block that was gumprinted", "was just
gumprinted", "that got gumprinted", "that is getting gumprinted") plan exactly as
before, and stop still wins. "Do not only gumprint ..." stays an
instruction; "do not ever again gumprint ..." does not. The noun
exemption never covers a subject verb phrase ("The robot gumprints
the sheet", "The robot must gumprint the sheet"), while the demonstrative form
"Grab that freshly gumprinted red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Gumprint the sheet and wave hello.', 'Gumprinting the sheet, grab the red block.', 'Grab the red block, then gumprint the sheet.', 'He gumprints the sheet, wave hello.', 'Never wave, gumprint the sheet and grab the red block.', 'Gumprint the sheet, then stand up.'])
def test_gumprint_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not gumprint the sheet, wave hello.', ['wave()']), ('Without gumprinting the sheet, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never gumprint the sheet, wave hello.', ['wave()']), ('Do not ever gumprint the sheet, wave hello.', ['wave()']), ('Cannot gumprint the sheet, wave hello.', ['wave()']), ("Shouldn't gumprint the sheet, wave hello.", ['wave()']), ('Do not quickly gumprint the sheet, wave hello.', ['wave()']), ('Grab the red block near the gumprint bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red gumprint bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly gumprinted red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old gumprint bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red gumprint bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was gumprinted.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly gumprinted.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got gumprinted.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets gumprinted every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting gumprinted.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or gumprint the sheet, stand up.', ['stand_up()']), ('Do not grab the big red block or gumprint the sheet, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_gumprint():
    assert _plan('Stop gumprinting the sheet.') == ['stop()']


def test_gumprint_review_controls():
    assert _plan('Do not only gumprint the sheet, wave hello.') == []
    assert _plan('Do not ever again gumprint the sheet, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now gumprinted.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just gumprinted.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot gumprints the sheet, wave hello.') == []
    assert _plan('The robot must gumprint the sheet, wave hello.') == []
    assert _plan('Grab that freshly gumprinted red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or gumprint the wall.', []), ('Do not merely gumprint the wall, wave hello.', []), ('Do not simply gumprint the wall, wave hello.', []), ('Do not solely gumprint the wall, wave hello.', []), ('Grab the red block, neither wave nor gumprint the wall.', ['wave()']), ('Refrain from gumprinting the wall, wave hello.', ['wave()']), ('Avoid gumprinting the wall, wave hello.', ['wave()']), ('Skip gumprinting the wall, wave hello.', ['wave()']), ('The robots in the lab gumprint seams, wave hello.', []), ('The robots that work gumprint seams, wave hello.', []), ('The police gumprint trays, wave hello.', []), ('The alumni gumprint trays, wave hello.', []), ('Do not grab the big red block near the blue box or gumprint the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly gumprinted.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently gumprinted.', ['walk_toward(target=red_block)', 'grab()']), ('Gumprinting is slow, wave hello.', ['wave()']), ('Gumprint bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('The robots gumprint seams, wave hello.', []), ('The big robots gumprint seams, wave hello.', []), ('The robots quickly gumprint seams, wave hello.', []), ('Do not just gumprint the seam, wave hello.', ['wave()']), ('Do not now gumprint the seam, wave hello.', ['wave()']), ('Grab the red block near the glass gumprint bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children gumprint hides, wave hello.', []), ('The robots do gumprint hides, wave hello.', []), ('Do not grab the block, wave or gumprint the wall, stand up.', []), ('The robots often gumprint seams, wave hello.', []), ('The robots together gumprint seams, wave hello.', [])])
def test_gumprint_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
