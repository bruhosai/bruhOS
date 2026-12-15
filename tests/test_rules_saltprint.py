"""Saltprint instruction must not plan the rest and report success.

No whitelist skill can saltprint, so planning the rest of the instruction
would seal a successful episode for saltprinting that never happened. The
planner must return no plan instead, while negated ("do not saltprint",
"without saltprinting", coordinated "do not grab or saltprint"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old saltprint bin", "my red saltprint bin", "the freshly saltprinted red block") --
and passive descriptions ("the red block that was saltprinted", "was just
saltprinted", "that got saltprinted", "that is getting saltprinted") plan exactly as
before, and stop still wins. "Do not only saltprint ..." stays an
instruction; "do not ever again saltprint ..." does not. The noun
exemption never covers a subject verb phrase ("The robot saltprints
the sheet", "The robot must saltprint the sheet"), while the demonstrative form
"Grab that freshly saltprinted red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Saltprint the sheet and wave hello.', 'Saltprinting the sheet, grab the red block.', 'Grab the red block, then saltprint the sheet.', 'He saltprints the sheet, wave hello.', 'Never wave, saltprint the sheet and grab the red block.', 'Saltprint the sheet, then stand up.'])
def test_saltprint_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not saltprint the sheet, wave hello.', ['wave()']), ('Without saltprinting the sheet, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never saltprint the sheet, wave hello.', ['wave()']), ('Do not ever saltprint the sheet, wave hello.', ['wave()']), ('Cannot saltprint the sheet, wave hello.', ['wave()']), ("Shouldn't saltprint the sheet, wave hello.", ['wave()']), ('Do not quickly saltprint the sheet, wave hello.', ['wave()']), ('Grab the red block near the saltprint bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red saltprint bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly saltprinted red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old saltprint bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red saltprint bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was saltprinted.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly saltprinted.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got saltprinted.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets saltprinted every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting saltprinted.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or saltprint the sheet, stand up.', ['stand_up()']), ('Do not grab the big red block or saltprint the sheet, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_saltprint():
    assert _plan('Stop saltprinting the sheet.') == ['stop()']


def test_saltprint_review_controls():
    assert _plan('Do not only saltprint the sheet, wave hello.') == []
    assert _plan('Do not ever again saltprint the sheet, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now saltprinted.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just saltprinted.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot saltprints the sheet, wave hello.') == []
    assert _plan('The robot must saltprint the sheet, wave hello.') == []
    assert _plan('Grab that freshly saltprinted red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or saltprint the wall.', []), ('Do not merely saltprint the wall, wave hello.', []), ('Do not simply saltprint the wall, wave hello.', []), ('Do not solely saltprint the wall, wave hello.', []), ('Grab the red block, neither wave nor saltprint the wall.', ['wave()']), ('Refrain from saltprinting the wall, wave hello.', ['wave()']), ('Avoid saltprinting the wall, wave hello.', ['wave()']), ('Skip saltprinting the wall, wave hello.', ['wave()']), ('The robots in the lab saltprint seams, wave hello.', []), ('The robots that work saltprint seams, wave hello.', []), ('The police saltprint trays, wave hello.', []), ('The alumni saltprint trays, wave hello.', []), ('Do not grab the big red block near the blue box or saltprint the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly saltprinted.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently saltprinted.', ['walk_toward(target=red_block)', 'grab()']), ('Saltprinting is slow, wave hello.', ['wave()']), ('Saltprint bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('The robots saltprint seams, wave hello.', []), ('The big robots saltprint seams, wave hello.', []), ('The robots quickly saltprint seams, wave hello.', []), ('Do not just saltprint the seam, wave hello.', ['wave()']), ('Do not now saltprint the seam, wave hello.', ['wave()']), ('Grab the red block near the glass saltprint bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children saltprint hides, wave hello.', []), ('The robots do saltprint hides, wave hello.', []), ('Do not grab the block, wave or saltprint the wall, stand up.', []), ('The robots often saltprint seams, wave hello.', []), ('The robots together saltprint seams, wave hello.', [])])
def test_saltprint_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
