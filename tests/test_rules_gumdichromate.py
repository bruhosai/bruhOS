"""Gumdichromate instruction must not plan the rest and report success.

No whitelist skill can gumdichromate, so planning the rest of the instruction
would seal a successful episode for gumdichromating that never happened. The
planner must return no plan instead, while negated ("do not gumdichromate",
"without gumdichromating", coordinated "do not grab or gumdichromate"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old gumdichromate bin", "my red gumdichromate bin", "the freshly gumdichromated red block") --
and passive descriptions ("the red block that was gumdichromated", "was just
gumdichromated", "that got gumdichromated", "that is getting gumdichromated") plan exactly as
before, and stop still wins. "Do not only gumdichromate ..." stays an
instruction; "do not ever again gumdichromate ..." does not. The noun
exemption never covers a subject verb phrase ("The robot gumdichromates
the sheet", "The robot must gumdichromate the sheet"), while the demonstrative form
"Grab that freshly gumdichromated red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Gumdichromate the sheet and wave hello.', 'Gumdichromating the sheet, grab the red block.', 'Grab the red block, then gumdichromate the sheet.', 'He gumdichromates the sheet, wave hello.', 'Never wave, gumdichromate the sheet and grab the red block.', 'Gumdichromate the sheet, then stand up.'])
def test_gumdichromate_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not gumdichromate the sheet, wave hello.', ['wave()']), ('Without gumdichromating the sheet, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never gumdichromate the sheet, wave hello.', ['wave()']), ('Do not ever gumdichromate the sheet, wave hello.', ['wave()']), ('Cannot gumdichromate the sheet, wave hello.', ['wave()']), ("Shouldn't gumdichromate the sheet, wave hello.", ['wave()']), ('Do not quickly gumdichromate the sheet, wave hello.', ['wave()']), ('Grab the red block near the gumdichromate bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red gumdichromate bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly gumdichromated red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old gumdichromate bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red gumdichromate bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was gumdichromated.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly gumdichromated.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got gumdichromated.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets gumdichromated every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting gumdichromated.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or gumdichromate the sheet, stand up.', ['stand_up()']), ('Do not grab the big red block or gumdichromate the sheet, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_gumdichromate():
    assert _plan('Stop gumdichromating the sheet.') == ['stop()']


def test_gumdichromate_review_controls():
    assert _plan('Do not only gumdichromate the sheet, wave hello.') == []
    assert _plan('Do not ever again gumdichromate the sheet, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now gumdichromated.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just gumdichromated.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot gumdichromates the sheet, wave hello.') == []
    assert _plan('The robot must gumdichromate the sheet, wave hello.') == []
    assert _plan('Grab that freshly gumdichromated red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or gumdichromate the wall.', []), ('Do not merely gumdichromate the wall, wave hello.', []), ('Do not simply gumdichromate the wall, wave hello.', []), ('Do not solely gumdichromate the wall, wave hello.', []), ('Grab the red block, neither wave nor gumdichromate the wall.', ['wave()']), ('Refrain from gumdichromating the wall, wave hello.', ['wave()']), ('Avoid gumdichromating the wall, wave hello.', ['wave()']), ('Skip gumdichromating the wall, wave hello.', ['wave()']), ('The robots in the lab gumdichromate seams, wave hello.', []), ('The robots that work gumdichromate seams, wave hello.', []), ('The police gumdichromate trays, wave hello.', []), ('The alumni gumdichromate trays, wave hello.', []), ('Do not grab the big red block near the blue box or gumdichromate the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly gumdichromated.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently gumdichromated.', ['walk_toward(target=red_block)', 'grab()']), ('Gumdichromating is slow, wave hello.', ['wave()']), ('Gumdichromate bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('The robots gumdichromate seams, wave hello.', []), ('The big robots gumdichromate seams, wave hello.', []), ('The robots quickly gumdichromate seams, wave hello.', []), ('Do not just gumdichromate the seam, wave hello.', ['wave()']), ('Do not now gumdichromate the seam, wave hello.', ['wave()']), ('Grab the red block near the glass gumdichromate bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children gumdichromate hides, wave hello.', []), ('The robots do gumdichromate hides, wave hello.', []), ('Do not grab the block, wave or gumdichromate the wall, stand up.', []), ('The robots often gumdichromate seams, wave hello.', []), ('The robots together gumdichromate seams, wave hello.', []), ('Grab the red block near the gumdichromates.', ['walk_toward(target=red_block)', 'grab()']), ('Get the interlining gumdichromated, wave hello.', []), ('Do a gumdichromate wave.', []), ('Do not grab and gumdichromate the wall, wave hello.', ['wave()']), ('Do not under any circumstances gumdichromate the wall, wave hello.', ['wave()']), ('Gu mdichromate the wall and wave hello.', []), ('Do not gu mdichromate the wall, wave hello.', ['wave()']), ('Grab the red block and use the gumdichromate on it.', []), ('Grab the red block and apply the gumdichromate to it.', []), ('Wave hello and pour the gumdichromate on the block.', []), ('Grab the red block near the gumdichromate on the table.', ['walk_toward(target=red_block)', 'grab()']), ('Gumdichromate is slow, wave hello.', ['wave()']), ('Gumdichromate coat is red, wave hello.', ['wave()']), ('The robots in the big red old lab gumdichromate seams, wave hello.', []), ('The robots that work in the big lab gumdichromate seams, wave hello.', []), ('Grab the red block gumdichromated yesterday.', ['walk_toward(target=red_block)', 'grab()']), ('Get the red block gumdichromated, wave hello.', []), ('Grab the red block that remains gumdichromated.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that seems gumdichromated.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or wave or gumdichromate the wall, stand up.', ['stand_up()']), ('Do not grab, wave, or gumdichromate the wall, stand up.', ['stand_up()']), ('No more gumdichromating, wave hello.', ['wave()']), ('Instead of gumdichromating, wave hello.', ['wave()']), ('Rather than gumdichromate the wall, wave hello.', ['wave()']), ('Instead of waving, gumdichromate the wall.', []), ('Gumdichromate-free boards are red, wave hello.', ['wave()']), ('Gumdichromating the board is slow, wave hello.', ['wave()']), ('Gumdichromating seams takes time, wave hello.', ['wave()']), ('Gumdichromating the board, grab the red block.', []), ('Gum-dichromate the wall and wave hello.', []), ('Do a gumdichromate.', []), ('Make a gumdichromate.', []), ('Perform a gumdichromate.', []), ('Give it a gumdichromate.', []), ('Do a gumdichromate on the seam, wave hello.', []), ('Do a quick gumdichromate, wave hello.', []), ('Do not do a gumdichromate, wave hello.', ['wave()']), ('Never give it a gumdichromate, wave hello.', ['wave()']), ('Grab the gumdichromate bin.', ['walk_toward(target=box)', 'grab()']), ('Make a gumdichromate bin, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('The robot gumdichromate pots, wave hello.', []), ('The robot gumdichromate cloth, wave hello.', []), ('The big robot gumdichromate pots, wave hello.', []), ('It gumdichromate pots, wave hello.', []), ('The red gumdichromate pots are red, wave hello.', ['wave()']), ('The gumdichromate pots are red, wave hello.', ['wave()']), ('The robot gumdichromate bin is red, wave hello.', ['wave()']), ('Do not grab or wave hello or gumdichromate the wall, stand up.', ['stand_up()']), ('Do not grab or kick the ball or gumdichromate the wall, stand up.', ['stand_up()']), ('Do not grab, wave hello, or gumdichromate the wall, stand up.', ['stand_up()']), ('Do not grab, kick the ball, or gumdichromate the wall, stand up.', ['stand_up()']), ('Do not grab or wave hello, gumdichromate the wall.', [])])
def test_gumdichromate_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
