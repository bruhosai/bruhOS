"""Perforate instruction must not plan the rest and report success.

No whitelist skill can perforate, so planning the rest of the instruction
would seal a successful episode for perforating that never happened. The
planner must return no plan instead, while negated ("do not perforate",
"without perforating", coordinated "do not grab or perforate"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old perforate bin", "my red perforate bin", "the freshly perforated red block") --
and passive descriptions ("the red block that was perforated", "was just
perforated", "that got perforated", "that is getting perforated") plan exactly as
before, and stop still wins. "Do not only perforate ..." stays an
instruction; "do not ever again perforate ..." does not. The noun
exemption never covers a subject verb phrase ("The robot perforates
the sheet", "The robot must perforate the sheet"), while the demonstrative form
"Grab that freshly perforated red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Perforate the sheet and wave hello.', 'Perforating the sheet, grab the red block.', 'Grab the red block, then perforate the sheet.', 'He perforates the sheet, wave hello.', 'Never wave, perforate the sheet and grab the red block.', 'Perforate the sheet, then stand up.'])
def test_perforate_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not perforate the sheet, wave hello.', ['wave()']), ('Without perforating the sheet, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never perforate the sheet, wave hello.', ['wave()']), ('Do not ever perforate the sheet, wave hello.', ['wave()']), ('Cannot perforate the sheet, wave hello.', ['wave()']), ("Shouldn't perforate the sheet, wave hello.", ['wave()']), ('Do not quickly perforate the sheet, wave hello.', ['wave()']), ('Grab the red block near the perforate bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red perforate bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly perforated red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old perforate bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red perforate bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was perforated.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly perforated.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got perforated.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets perforated every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting perforated.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or perforate the sheet, stand up.', ['stand_up()']), ('Do not grab the big red block or perforate the sheet, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_perforate():
    assert _plan('Stop perforating the sheet.') == ['stop()']


def test_perforate_review_controls():
    assert _plan('Do not only perforate the sheet, wave hello.') == []
    assert _plan('Do not ever again perforate the sheet, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now perforated.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just perforated.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot perforates the sheet, wave hello.') == []
    assert _plan('The robot must perforate the sheet, wave hello.') == []
    assert _plan('Grab that freshly perforated red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or perforate the wall.', []), ('Do not merely perforate the wall, wave hello.', []), ('Do not simply perforate the wall, wave hello.', []), ('Do not grab or perforate the wall, wave hello.', ['wave()']), ('Do not grab the big red block or perforate the wall, wave hello.', ['wave()']), ('The robots perforate seams, wave hello.', []), ('The big robots perforate seams, wave hello.', []), ('The robots quickly perforate seams, wave hello.', []), ('Do not just perforate the seam, wave hello.', ['wave()']), ('Do not now perforate the seam, wave hello.', ['wave()']), ('Grab the red block near the glass perforate bin.', ['walk_toward(target=red_block)', 'grab()'])])
def test_perforate_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
