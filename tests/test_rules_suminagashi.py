"""Suminagashi instruction must not plan the rest and report success.

No whitelist skill can suminagashi, so planning the rest of the instruction
would seal a successful episode for suminagashiing that never happened. The
planner must return no plan instead, while negated ("do not suminagashi",
"without suminagashiing", coordinated "do not grab or suminagashi"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old suminagashi bin", "my red suminagashi bin", "the freshly suminagashied red block") --
and passive descriptions ("the red block that was suminagashied", "was just
suminagashied", "that got suminagashied", "that is getting suminagashied") plan exactly as
before, and stop still wins. "Do not only suminagashi ..." stays an
instruction; "do not ever again suminagashi ..." does not. The noun
exemption never covers a subject verb phrase ("The robot suminagashis
the sheet", "The robot must suminagashi the sheet"), while the demonstrative form
"Grab that freshly suminagashied red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Suminagashi the sheet and wave hello.', 'Suminagashiing the sheet, grab the red block.', 'Grab the red block, then suminagashi the sheet.', 'He suminagashis the sheet, wave hello.', 'Never wave, suminagashi the sheet and grab the red block.', 'Suminagashi the sheet, then stand up.'])
def test_suminagashi_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not suminagashi the sheet, wave hello.', ['wave()']), ('Without suminagashiing the sheet, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never suminagashi the sheet, wave hello.', ['wave()']), ('Do not ever suminagashi the sheet, wave hello.', ['wave()']), ('Cannot suminagashi the sheet, wave hello.', ['wave()']), ("Shouldn't suminagashi the sheet, wave hello.", ['wave()']), ('Do not quickly suminagashi the sheet, wave hello.', ['wave()']), ('Grab the red block near the suminagashi bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red suminagashi bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly suminagashied red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old suminagashi bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red suminagashi bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was suminagashied.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly suminagashied.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got suminagashied.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets suminagashied every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting suminagashied.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or suminagashi the sheet, stand up.', ['stand_up()']), ('Do not grab the big red block or suminagashi the sheet, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_suminagashi():
    assert _plan('Stop suminagashiing the sheet.') == ['stop()']


def test_suminagashi_review_controls():
    assert _plan('Do not only suminagashi the sheet, wave hello.') == []
    assert _plan('Do not ever again suminagashi the sheet, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now suminagashied.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just suminagashied.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot suminagashis the sheet, wave hello.') == []
    assert _plan('The robot must suminagashi the sheet, wave hello.') == []
    assert _plan('Grab that freshly suminagashied red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or suminagashi the wall.', []), ('Do not merely suminagashi the wall, wave hello.', []), ('Do not simply suminagashi the wall, wave hello.', []), ('Do not solely suminagashi the wall, wave hello.', []), ('Grab the red block, neither wave nor suminagashi the wall.', ['wave()']), ('Refrain from suminagashiing the wall, wave hello.', ['wave()']), ('Avoid suminagashiing the wall, wave hello.', ['wave()']), ('Skip suminagashiing the wall, wave hello.', ['wave()']), ('The robots in the lab suminagashi seams, wave hello.', []), ('The robots that work suminagashi seams, wave hello.', []), ('The police suminagashi trays, wave hello.', []), ('The alumni suminagashi trays, wave hello.', []), ('Do not grab the big red block near the blue box or suminagashi the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly suminagashied.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently suminagashied.', ['walk_toward(target=red_block)', 'grab()']), ('Suminagashiing is slow, wave hello.', ['wave()']), ('Suminagashi bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('The robots suminagashi seams, wave hello.', []), ('The big robots suminagashi seams, wave hello.', []), ('The robots quickly suminagashi seams, wave hello.', []), ('Do not just suminagashi the seam, wave hello.', ['wave()']), ('Do not now suminagashi the seam, wave hello.', ['wave()']), ('Grab the red block near the glass suminagashi bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children suminagashi hides, wave hello.', []), ('The robots do suminagashi hides, wave hello.', []), ('Do not grab the block, wave or suminagashi the wall, stand up.', []), ('The robots often suminagashi seams, wave hello.', []), ('The robots together suminagashi seams, wave hello.', [])])
def test_suminagashi_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
