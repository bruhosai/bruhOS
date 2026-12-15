"""Kallitype instruction must not plan the rest and report success.

No whitelist skill can kallitype, so planning the rest of the instruction
would seal a successful episode for kallityping that never happened. The
planner must return no plan instead, while negated ("do not kallitype",
"without kallityping", coordinated "do not grab or kallitype"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old kallitype bin", "my red kallitype bin", "the freshly kallityped red block") --
and passive descriptions ("the red block that was kallityped", "was just
kallityped", "that got kallityped", "that is getting kallityped") plan exactly as
before, and stop still wins. "Do not only kallitype ..." stays an
instruction; "do not ever again kallitype ..." does not. The noun
exemption never covers a subject verb phrase ("The robot kallitypes
the sheet", "The robot must kallitype the sheet"), while the demonstrative form
"Grab that freshly kallityped red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Kallitype the sheet and wave hello.', 'Kallityping the sheet, grab the red block.', 'Grab the red block, then kallitype the sheet.', 'He kallitypes the sheet, wave hello.', 'Never wave, kallitype the sheet and grab the red block.', 'Kallitype the sheet, then stand up.'])
def test_kallitype_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not kallitype the sheet, wave hello.', ['wave()']), ('Without kallityping the sheet, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never kallitype the sheet, wave hello.', ['wave()']), ('Do not ever kallitype the sheet, wave hello.', ['wave()']), ('Cannot kallitype the sheet, wave hello.', ['wave()']), ("Shouldn't kallitype the sheet, wave hello.", ['wave()']), ('Do not quickly kallitype the sheet, wave hello.', ['wave()']), ('Grab the red block near the kallitype bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red kallitype bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly kallityped red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old kallitype bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red kallitype bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was kallityped.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly kallityped.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got kallityped.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets kallityped every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting kallityped.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or kallitype the sheet, stand up.', ['stand_up()']), ('Do not grab the big red block or kallitype the sheet, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_kallitype():
    assert _plan('Stop kallityping the sheet.') == ['stop()']


def test_kallitype_review_controls():
    assert _plan('Do not only kallitype the sheet, wave hello.') == []
    assert _plan('Do not ever again kallitype the sheet, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now kallityped.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just kallityped.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot kallitypes the sheet, wave hello.') == []
    assert _plan('The robot must kallitype the sheet, wave hello.') == []
    assert _plan('Grab that freshly kallityped red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or kallitype the wall.', []), ('Do not merely kallitype the wall, wave hello.', []), ('Do not simply kallitype the wall, wave hello.', []), ('Do not solely kallitype the wall, wave hello.', []), ('Grab the red block, neither wave nor kallitype the wall.', ['wave()']), ('Refrain from kallityping the wall, wave hello.', ['wave()']), ('Avoid kallityping the wall, wave hello.', ['wave()']), ('Skip kallityping the wall, wave hello.', ['wave()']), ('The robots in the lab kallitype seams, wave hello.', []), ('The robots that work kallitype seams, wave hello.', []), ('The police kallitype trays, wave hello.', []), ('The alumni kallitype trays, wave hello.', []), ('Do not grab the big red block near the blue box or kallitype the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly kallityped.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently kallityped.', ['walk_toward(target=red_block)', 'grab()']), ('Kallityping is slow, wave hello.', ['wave()']), ('Kallitype bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('The robots kallitype seams, wave hello.', []), ('The big robots kallitype seams, wave hello.', []), ('The robots quickly kallitype seams, wave hello.', []), ('Do not just kallitype the seam, wave hello.', ['wave()']), ('Do not now kallitype the seam, wave hello.', ['wave()']), ('Grab the red block near the glass kallitype bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children kallitype hides, wave hello.', []), ('The robots do kallitype hides, wave hello.', []), ('Do not grab the block, wave or kallitype the wall, stand up.', []), ('The robots often kallitype seams, wave hello.', []), ('The robots together kallitype seams, wave hello.', [])])
def test_kallitype_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
