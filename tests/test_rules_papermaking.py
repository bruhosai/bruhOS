"""Papermaking instruction must not plan the rest and report success.

No whitelist skill can papermaking, so planning the rest of the instruction
would seal a successful episode for papermakinging that never happened. The
planner must return no plan instead, while negated ("do not papermaking",
"without papermakinging", coordinated "do not grab or papermaking"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old papermaking bin", "my red papermaking bin", "the freshly papermakinged red block") --
and passive descriptions ("the red block that was papermakinged", "was just
papermakinged", "that got papermakinged", "that is getting papermakinged") plan exactly as
before, and stop still wins. "Do not only papermaking ..." stays an
instruction; "do not ever again papermaking ..." does not. The noun
exemption never covers a subject verb phrase ("The robot papermakings
the sheet", "The robot must papermaking the sheet"), while the demonstrative form
"Grab that freshly papermakinged red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Papermaking the sheet and wave hello.', 'Papermakinging the sheet, grab the red block.', 'Grab the red block, then papermaking the sheet.', 'He papermakings the sheet, wave hello.', 'Never wave, papermaking the sheet and grab the red block.', 'Papermaking the sheet, then stand up.'])
def test_papermaking_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not papermaking the sheet, wave hello.', ['wave()']), ('Without papermakinging the sheet, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never papermaking the sheet, wave hello.', ['wave()']), ('Do not ever papermaking the sheet, wave hello.', ['wave()']), ('Cannot papermaking the sheet, wave hello.', ['wave()']), ("Shouldn't papermaking the sheet, wave hello.", ['wave()']), ('Do not quickly papermaking the sheet, wave hello.', ['wave()']), ('Grab the red block near the papermaking bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red papermaking bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly papermakinged red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old papermaking bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red papermaking bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was papermakinged.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly papermakinged.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got papermakinged.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets papermakinged every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting papermakinged.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or papermaking the sheet, stand up.', ['stand_up()']), ('Do not grab the big red block or papermaking the sheet, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_papermaking():
    assert _plan('Stop papermakinging the sheet.') == ['stop()']


def test_papermaking_review_controls():
    assert _plan('Do not only papermaking the sheet, wave hello.') == []
    assert _plan('Do not ever again papermaking the sheet, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now papermakinged.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just papermakinged.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot papermakings the sheet, wave hello.') == []
    assert _plan('The robot must papermaking the sheet, wave hello.') == []
    assert _plan('Grab that freshly papermakinged red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or papermaking the wall.', []), ('Do not merely papermaking the wall, wave hello.', []), ('Do not simply papermaking the wall, wave hello.', []), ('Do not solely papermaking the wall, wave hello.', []), ('Grab the red block, neither wave nor papermaking the wall.', ['wave()']), ('Refrain from papermakinging the wall, wave hello.', ['wave()']), ('Avoid papermakinging the wall, wave hello.', ['wave()']), ('Skip papermakinging the wall, wave hello.', ['wave()']), ('The robots in the lab papermaking seams, wave hello.', []), ('The robots that work papermaking seams, wave hello.', []), ('The police papermaking trays, wave hello.', []), ('The alumni papermaking trays, wave hello.', []), ('Do not grab the big red block near the blue box or papermaking the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly papermakinged.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently papermakinged.', ['walk_toward(target=red_block)', 'grab()']), ('Papermakinging is slow, wave hello.', ['wave()']), ('Papermaking bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('The robots papermaking seams, wave hello.', []), ('The big robots papermaking seams, wave hello.', []), ('The robots quickly papermaking seams, wave hello.', []), ('Do not just papermaking the seam, wave hello.', ['wave()']), ('Do not now papermaking the seam, wave hello.', ['wave()']), ('Grab the red block near the glass papermaking bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children papermaking hides, wave hello.', []), ('The robots do papermaking hides, wave hello.', []), ('Do not grab the block, wave or papermaking the wall, stand up.', []), ('The robots often papermaking seams, wave hello.', []), ('The robots together papermaking seams, wave hello.', []), ('Grab the red block near the papermakings.', ['walk_toward(target=red_block)', 'grab()']), ('Get the interlining papermakinged, wave hello.', []), ('Do a papermaking wave.', []), ('Do not grab and papermaking the wall, wave hello.', ['wave()']), ('Do not under any circumstances papermaking the wall, wave hello.', ['wave()']), ('Pa permaking the wall and wave hello.', []), ('Do not pa permaking the wall, wave hello.', ['wave()']), ('Grab the red block and use the papermaking on it.', []), ('Grab the red block and apply the papermaking to it.', []), ('Wave hello and pour the papermaking on the block.', []), ('Grab the red block near the papermaking on the table.', ['walk_toward(target=red_block)', 'grab()']), ('Papermaking is slow, wave hello.', ['wave()']), ('Papermaking coat is red, wave hello.', ['wave()']), ('The robots in the big red old lab papermaking seams, wave hello.', []), ('The robots that work in the big lab papermaking seams, wave hello.', []), ('Grab the red block papermakinged yesterday.', ['walk_toward(target=red_block)', 'grab()']), ('Get the red block papermakinged, wave hello.', []), ('Grab the red block that remains papermakinged.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that seems papermakinged.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or wave or papermaking the wall, stand up.', ['stand_up()']), ('Do not grab, wave, or papermaking the wall, stand up.', ['stand_up()']), ('No more papermakinging, wave hello.', ['wave()']), ('Instead of papermakinging, wave hello.', ['wave()']), ('Rather than papermaking the wall, wave hello.', ['wave()']), ('Instead of waving, papermaking the wall.', []), ('Papermaking-free boards are red, wave hello.', ['wave()']), ('Papermakinging the board is slow, wave hello.', ['wave()']), ('Papermakinging seams takes time, wave hello.', ['wave()']), ('Papermakinging the board, grab the red block.', []), ('Pap-ermaking the wall and wave hello.', []), ('Do a papermaking.', []), ('Make a papermaking.', []), ('Perform a papermaking.', []), ('Give it a papermaking.', []), ('Do a papermaking on the seam, wave hello.', []), ('Do a quick papermaking, wave hello.', []), ('Do not do a papermaking, wave hello.', ['wave()']), ('Never give it a papermaking, wave hello.', ['wave()']), ('Grab the papermaking bin.', ['walk_toward(target=box)', 'grab()']), ('Make a papermaking bin, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('The robot papermaking pots, wave hello.', []), ('The robot papermaking cloth, wave hello.', []), ('The big robot papermaking pots, wave hello.', []), ('It papermaking pots, wave hello.', []), ('The red papermaking pots are red, wave hello.', ['wave()']), ('The papermaking pots are red, wave hello.', ['wave()']), ('The robot papermaking bin is red, wave hello.', ['wave()']), ('Do not grab or wave hello or papermaking the wall, stand up.', ['stand_up()']), ('Do not grab or kick the ball or papermaking the wall, stand up.', ['stand_up()']), ('Do not grab, wave hello, or papermaking the wall, stand up.', ['stand_up()']), ('Do not grab, kick the ball, or papermaking the wall, stand up.', ['stand_up()']), ('Do not grab or wave hello, papermaking the wall.', [])])
def test_papermaking_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
