"""Ozotype instruction must not plan the rest and report success.

No whitelist skill can ozotype, so planning the rest of the instruction
would seal a successful episode for ozotyping that never happened. The
planner must return no plan instead, while negated ("do not ozotype",
"without ozotyping", coordinated "do not grab or ozotype"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old ozotype bin", "my red ozotype bin", "the freshly ozotyped red block") --
and passive descriptions ("the red block that was ozotyped", "was just
ozotyped", "that got ozotyped", "that is getting ozotyped") plan exactly as
before, and stop still wins. "Do not only ozotype ..." stays an
instruction; "do not ever again ozotype ..." does not. The noun
exemption never covers a subject verb phrase ("The robot ozotypes
the sheet", "The robot must ozotype the sheet"), while the demonstrative form
"Grab that freshly ozotyped red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Ozotype the sheet and wave hello.', 'Ozotyping the sheet, grab the red block.', 'Grab the red block, then ozotype the sheet.', 'He ozotypes the sheet, wave hello.', 'Never wave, ozotype the sheet and grab the red block.', 'Ozotype the sheet, then stand up.'])
def test_ozotype_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not ozotype the sheet, wave hello.', ['wave()']), ('Without ozotyping the sheet, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never ozotype the sheet, wave hello.', ['wave()']), ('Do not ever ozotype the sheet, wave hello.', ['wave()']), ('Cannot ozotype the sheet, wave hello.', ['wave()']), ("Shouldn't ozotype the sheet, wave hello.", ['wave()']), ('Do not quickly ozotype the sheet, wave hello.', ['wave()']), ('Grab the red block near the ozotype bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red ozotype bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly ozotyped red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old ozotype bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red ozotype bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was ozotyped.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly ozotyped.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got ozotyped.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets ozotyped every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting ozotyped.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or ozotype the sheet, stand up.', ['stand_up()']), ('Do not grab the big red block or ozotype the sheet, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_ozotype():
    assert _plan('Stop ozotyping the sheet.') == ['stop()']


def test_ozotype_review_controls():
    assert _plan('Do not only ozotype the sheet, wave hello.') == []
    assert _plan('Do not ever again ozotype the sheet, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now ozotyped.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just ozotyped.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot ozotypes the sheet, wave hello.') == []
    assert _plan('The robot must ozotype the sheet, wave hello.') == []
    assert _plan('Grab that freshly ozotyped red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or ozotype the wall.', []), ('Do not merely ozotype the wall, wave hello.', []), ('Do not simply ozotype the wall, wave hello.', []), ('Do not solely ozotype the wall, wave hello.', []), ('Grab the red block, neither wave nor ozotype the wall.', ['wave()']), ('Refrain from ozotyping the wall, wave hello.', ['wave()']), ('Avoid ozotyping the wall, wave hello.', ['wave()']), ('Skip ozotyping the wall, wave hello.', ['wave()']), ('The robots in the lab ozotype seams, wave hello.', []), ('The robots that work ozotype seams, wave hello.', []), ('The police ozotype trays, wave hello.', []), ('The alumni ozotype trays, wave hello.', []), ('Do not grab the big red block near the blue box or ozotype the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly ozotyped.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently ozotyped.', ['walk_toward(target=red_block)', 'grab()']), ('Ozotyping is slow, wave hello.', ['wave()']), ('Ozotype bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('The robots ozotype seams, wave hello.', []), ('The big robots ozotype seams, wave hello.', []), ('The robots quickly ozotype seams, wave hello.', []), ('Do not just ozotype the seam, wave hello.', ['wave()']), ('Do not now ozotype the seam, wave hello.', ['wave()']), ('Grab the red block near the glass ozotype bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children ozotype hides, wave hello.', []), ('The robots do ozotype hides, wave hello.', []), ('Do not grab the block, wave or ozotype the wall, stand up.', []), ('The robots often ozotype seams, wave hello.', []), ('The robots together ozotype seams, wave hello.', []), ('Grab the red block near the ozotypes.', ['walk_toward(target=red_block)', 'grab()']), ('Get the interlining ozotyped, wave hello.', []), ('Do a ozotype wave.', []), ('Do not grab and ozotype the wall, wave hello.', ['wave()']), ('Do not under any circumstances ozotype the wall, wave hello.', ['wave()']), ('Oz otype the wall and wave hello.', []), ('Do not oz otype the wall, wave hello.', ['wave()']), ('Grab the red block and use the ozotype on it.', []), ('Grab the red block and apply the ozotype to it.', []), ('Wave hello and pour the ozotype on the block.', []), ('Grab the red block near the ozotype on the table.', ['walk_toward(target=red_block)', 'grab()']), ('Ozotype is slow, wave hello.', ['wave()']), ('Ozotype coat is red, wave hello.', ['wave()']), ('The robots in the big red old lab ozotype seams, wave hello.', []), ('The robots that work in the big lab ozotype seams, wave hello.', []), ('Grab the red block ozotyped yesterday.', ['walk_toward(target=red_block)', 'grab()']), ('Get the red block ozotyped, wave hello.', []), ('Grab the red block that remains ozotyped.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that seems ozotyped.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or wave or ozotype the wall, stand up.', ['stand_up()']), ('Do not grab, wave, or ozotype the wall, stand up.', ['stand_up()']), ('No more ozotyping, wave hello.', ['wave()']), ('Instead of ozotyping, wave hello.', ['wave()']), ('Rather than ozotype the wall, wave hello.', ['wave()']), ('Instead of waving, ozotype the wall.', []), ('Ozotype-free boards are red, wave hello.', ['wave()']), ('Ozotyping the board is slow, wave hello.', ['wave()']), ('Ozotyping seams takes time, wave hello.', ['wave()']), ('Ozotyping the board, grab the red block.', []), ('Ozo-type the wall and wave hello.', []), ('Do a ozotype.', []), ('Make a ozotype.', []), ('Perform a ozotype.', []), ('Give it a ozotype.', []), ('Do a ozotype on the seam, wave hello.', []), ('Do a quick ozotype, wave hello.', []), ('Do not do a ozotype, wave hello.', ['wave()']), ('Never give it a ozotype, wave hello.', ['wave()']), ('Grab the ozotype bin.', ['walk_toward(target=box)', 'grab()']), ('Make a ozotype bin, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('The robot ozotype pots, wave hello.', []), ('The robot ozotype cloth, wave hello.', []), ('The big robot ozotype pots, wave hello.', []), ('It ozotype pots, wave hello.', []), ('The red ozotype pots are red, wave hello.', ['wave()']), ('The ozotype pots are red, wave hello.', ['wave()']), ('The robot ozotype bin is red, wave hello.', ['wave()']), ('Do not grab or wave hello or ozotype the wall, stand up.', ['stand_up()']), ('Do not grab or kick the ball or ozotype the wall, stand up.', ['stand_up()']), ('Do not grab, wave hello, or ozotype the wall, stand up.', ['stand_up()']), ('Do not grab, kick the ball, or ozotype the wall, stand up.', ['stand_up()']), ('Do not grab or wave hello, ozotype the wall.', [])])
def test_ozotype_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
