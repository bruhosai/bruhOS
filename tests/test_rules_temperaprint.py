"""Temperaprint instruction must not plan the rest and report success.

No whitelist skill can temperaprint, so planning the rest of the instruction
would seal a successful episode for temperaprinting that never happened. The
planner must return no plan instead, while negated ("do not temperaprint",
"without temperaprinting", coordinated "do not grab or temperaprint"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old temperaprint bin", "my red temperaprint bin", "the freshly temperaprinted red block") --
and passive descriptions ("the red block that was temperaprinted", "was just
temperaprinted", "that got temperaprinted", "that is getting temperaprinted") plan exactly as
before, and stop still wins. "Do not only temperaprint ..." stays an
instruction; "do not ever again temperaprint ..." does not. The noun
exemption never covers a subject verb phrase ("The robot temperaprints
the sheet", "The robot must temperaprint the sheet"), while the demonstrative form
"Grab that freshly temperaprinted red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Temperaprint the sheet and wave hello.', 'Temperaprinting the sheet, grab the red block.', 'Grab the red block, then temperaprint the sheet.', 'He temperaprints the sheet, wave hello.', 'Never wave, temperaprint the sheet and grab the red block.', 'Temperaprint the sheet, then stand up.'])
def test_temperaprint_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not temperaprint the sheet, wave hello.', ['wave()']), ('Without temperaprinting the sheet, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never temperaprint the sheet, wave hello.', ['wave()']), ('Do not ever temperaprint the sheet, wave hello.', ['wave()']), ('Cannot temperaprint the sheet, wave hello.', ['wave()']), ("Shouldn't temperaprint the sheet, wave hello.", ['wave()']), ('Do not quickly temperaprint the sheet, wave hello.', ['wave()']), ('Grab the red block near the temperaprint bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red temperaprint bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly temperaprinted red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old temperaprint bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red temperaprint bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was temperaprinted.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly temperaprinted.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got temperaprinted.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets temperaprinted every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting temperaprinted.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or temperaprint the sheet, stand up.', ['stand_up()']), ('Do not grab the big red block or temperaprint the sheet, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_temperaprint():
    assert _plan('Stop temperaprinting the sheet.') == ['stop()']


def test_temperaprint_review_controls():
    assert _plan('Do not only temperaprint the sheet, wave hello.') == []
    assert _plan('Do not ever again temperaprint the sheet, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now temperaprinted.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just temperaprinted.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot temperaprints the sheet, wave hello.') == []
    assert _plan('The robot must temperaprint the sheet, wave hello.') == []
    assert _plan('Grab that freshly temperaprinted red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or temperaprint the wall.', []), ('Do not merely temperaprint the wall, wave hello.', []), ('Do not simply temperaprint the wall, wave hello.', []), ('Do not solely temperaprint the wall, wave hello.', []), ('Grab the red block, neither wave nor temperaprint the wall.', ['wave()']), ('Refrain from temperaprinting the wall, wave hello.', ['wave()']), ('Avoid temperaprinting the wall, wave hello.', ['wave()']), ('Skip temperaprinting the wall, wave hello.', ['wave()']), ('The robots in the lab temperaprint seams, wave hello.', []), ('The robots that work temperaprint seams, wave hello.', []), ('The police temperaprint trays, wave hello.', []), ('The alumni temperaprint trays, wave hello.', []), ('Do not grab the big red block near the blue box or temperaprint the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly temperaprinted.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently temperaprinted.', ['walk_toward(target=red_block)', 'grab()']), ('Temperaprinting is slow, wave hello.', ['wave()']), ('Temperaprint bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('The robots temperaprint seams, wave hello.', []), ('The big robots temperaprint seams, wave hello.', []), ('The robots quickly temperaprint seams, wave hello.', []), ('Do not just temperaprint the seam, wave hello.', ['wave()']), ('Do not now temperaprint the seam, wave hello.', ['wave()']), ('Grab the red block near the glass temperaprint bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children temperaprint hides, wave hello.', []), ('The robots do temperaprint hides, wave hello.', []), ('Do not grab the block, wave or temperaprint the wall, stand up.', []), ('The robots often temperaprint seams, wave hello.', []), ('The robots together temperaprint seams, wave hello.', []), ('Grab the red block near the temperaprints.', ['walk_toward(target=red_block)', 'grab()']), ('Get the interlining temperaprinted, wave hello.', []), ('Do a temperaprint wave.', []), ('Do not grab and temperaprint the wall, wave hello.', ['wave()']), ('Do not under any circumstances temperaprint the wall, wave hello.', ['wave()']), ('Te mperaprint the wall and wave hello.', []), ('Do not te mperaprint the wall, wave hello.', ['wave()']), ('Grab the red block and use the temperaprint on it.', []), ('Grab the red block and apply the temperaprint to it.', []), ('Wave hello and pour the temperaprint on the block.', []), ('Grab the red block near the temperaprint on the table.', ['walk_toward(target=red_block)', 'grab()']), ('Temperaprint is slow, wave hello.', ['wave()']), ('Temperaprint coat is red, wave hello.', ['wave()']), ('The robots in the big red old lab temperaprint seams, wave hello.', []), ('The robots that work in the big lab temperaprint seams, wave hello.', []), ('Grab the red block temperaprinted yesterday.', ['walk_toward(target=red_block)', 'grab()']), ('Get the red block temperaprinted, wave hello.', []), ('Grab the red block that remains temperaprinted.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that seems temperaprinted.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or wave or temperaprint the wall, stand up.', ['stand_up()']), ('Do not grab, wave, or temperaprint the wall, stand up.', ['stand_up()']), ('No more temperaprinting, wave hello.', ['wave()']), ('Instead of temperaprinting, wave hello.', ['wave()']), ('Rather than temperaprint the wall, wave hello.', ['wave()']), ('Instead of waving, temperaprint the wall.', []), ('Temperaprint-free boards are red, wave hello.', ['wave()']), ('Temperaprinting the board is slow, wave hello.', ['wave()']), ('Temperaprinting seams takes time, wave hello.', ['wave()']), ('Temperaprinting the board, grab the red block.', []), ('Tem-peraprint the wall and wave hello.', []), ('Do a temperaprint.', []), ('Make a temperaprint.', []), ('Perform a temperaprint.', []), ('Give it a temperaprint.', []), ('Do a temperaprint on the seam, wave hello.', []), ('Do a quick temperaprint, wave hello.', []), ('Do not do a temperaprint, wave hello.', ['wave()']), ('Never give it a temperaprint, wave hello.', ['wave()']), ('Grab the temperaprint bin.', ['walk_toward(target=box)', 'grab()']), ('Make a temperaprint bin, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('The robot temperaprint pots, wave hello.', []), ('The robot temperaprint cloth, wave hello.', []), ('The big robot temperaprint pots, wave hello.', []), ('It temperaprint pots, wave hello.', []), ('The red temperaprint pots are red, wave hello.', ['wave()']), ('The temperaprint pots are red, wave hello.', ['wave()']), ('The robot temperaprint bin is red, wave hello.', ['wave()']), ('Do not grab or wave hello or temperaprint the wall, stand up.', ['stand_up()']), ('Do not grab or kick the ball or temperaprint the wall, stand up.', ['stand_up()']), ('Do not grab, wave hello, or temperaprint the wall, stand up.', ['stand_up()']), ('Do not grab, kick the ball, or temperaprint the wall, stand up.', ['stand_up()']), ('Do not grab or wave hello, temperaprint the wall.', [])])
def test_temperaprint_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
