"""Ikat instruction must not plan the rest and report success.

No whitelist skill can ikat, so planning the rest of the instruction
would seal a successful episode for ikating that never happened. The
planner must return no plan instead, while negated ("do not ikat",
"without ikating", coordinated "do not grab or ikat"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old ikat bin", "my red ikat bin", "the freshly ikated red block") --
and passive descriptions ("the red block that was ikated", "was just
ikated", "that got ikated", "that is getting ikated") plan exactly as
before, and stop still wins. "Do not only ikat ..." stays an
instruction; "do not ever again ikat ..." does not. The noun
exemption never covers a subject verb phrase ("The robot ikats
the cloth", "The robot must ikat the cloth"), while the demonstrative form
"Grab that freshly ikated red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Ikat the cloth and wave hello.', 'Ikating the cloth, grab the red block.', 'Grab the red block, then ikat the cloth.', 'He ikats the cloth, wave hello.', 'Never wave, ikat the cloth and grab the red block.', 'Ikat the cloth, then stand up.'])
def test_ikat_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not ikat the cloth, wave hello.', ['wave()']), ('Without ikating the cloth, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never ikat the cloth, wave hello.', ['wave()']), ('Do not ever ikat the cloth, wave hello.', ['wave()']), ('Cannot ikat the cloth, wave hello.', ['wave()']), ("Shouldn't ikat the cloth, wave hello.", ['wave()']), ('Do not quickly ikat the cloth, wave hello.', ['wave()']), ('Grab the red block near the ikat bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red ikat bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly ikated red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old ikat bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red ikat bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was ikated.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly ikated.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got ikated.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets ikated every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting ikated.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or ikat the cloth, stand up.', ['stand_up()']), ('Do not grab the big red block or ikat the cloth, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_ikat():
    assert _plan('Stop ikating the cloth.') == ['stop()']


def test_ikat_review_controls():
    assert _plan('Do not only ikat the cloth, wave hello.') == []
    assert _plan('Do not ever again ikat the cloth, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now ikated.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just ikated.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot ikats the cloth, wave hello.') == []
    assert _plan('The robot must ikat the cloth, wave hello.') == []
    assert _plan('Grab that freshly ikated red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or ikat the wall.', []), ('Do not merely ikat the wall, wave hello.', []), ('Do not simply ikat the wall, wave hello.', []), ('Do not solely ikat the wall, wave hello.', []), ('Grab the red block, neither wave nor ikat the wall.', ['wave()']), ('Refrain from ikating the wall, wave hello.', ['wave()']), ('Avoid ikating the wall, wave hello.', ['wave()']), ('Skip ikating the wall, wave hello.', ['wave()']), ('The robots in the lab ikat seams, wave hello.', []), ('The robots that work ikat seams, wave hello.', []), ('The police ikat trays, wave hello.', []), ('The alumni ikat trays, wave hello.', []), ('Do not grab the big red block near the blue box or ikat the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly ikated.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently ikated.', ['walk_toward(target=red_block)', 'grab()']), ('Ikating is slow, wave hello.', ['wave()']), ('Ikat bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('The robots ikat seams, wave hello.', []), ('The big robots ikat seams, wave hello.', []), ('The robots quickly ikat seams, wave hello.', []), ('Do not just ikat the seam, wave hello.', ['wave()']), ('Do not now ikat the seam, wave hello.', ['wave()']), ('Grab the red block near the glass ikat bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children ikat hides, wave hello.', []), ('The robots do ikat hides, wave hello.', []), ('Do not grab the block, wave or ikat the wall, stand up.', []), ('The robots often ikat seams, wave hello.', []), ('The robots together ikat seams, wave hello.', [])])
def test_ikat_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or ikat the wall.', []), ('Do not merely ikat the wall, wave hello.', []), ('Do not simply ikat the wall, wave hello.', []), ('Do not solely ikat the wall, wave hello.', []), ('Do not grab or ikat the wall, wave hello.', ['wave()']), ('Do not grab the big red block or ikat the wall, wave hello.', ['wave()']), ('Grab the red block, neither wave nor ikat the wall.', ['wave()']), ('Refrain from ikating the wall, wave hello.', ['wave()']), ('Avoid ikating the wall, wave hello.', ['wave()']), ('Skip ikating the wall, wave hello.', ['wave()']), ('The robots in the lab ikat seams, wave hello.', []), ('The robots that work ikat seams, wave hello.', []), ('The police ikat trays, wave hello.', []), ('The alumni ikat trays, wave hello.', []), ('Do not grab the big red block near the blue box or ikat the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly ikated.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently ikated.', ['walk_toward(target=red_block)', 'grab()']), ('Ikating is slow, wave hello.', ['wave()']), ('Ikat bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the ikats.', ['walk_toward(target=red_block)', 'grab()']), ('Get the interlining ikated, wave hello.', []), ('Do a ikat wave.', []), ('Do not grab and ikat the wall, wave hello.', ['wave()']), ('Do not under any circumstances ikat the wall, wave hello.', ['wave()']), ('Ik at the wall and wave hello.', []), ('Do not ik at the wall, wave hello.', ['wave()']), ('Grab the red block and use the ikat on it.', []), ('Grab the red block and apply the ikat to it.', []), ('Wave hello and pour the ikat on the block.', []), ('Grab the red block near the ikat on the table.', ['walk_toward(target=red_block)', 'grab()']), ('Ikat is slow, wave hello.', ['wave()']), ('Ikat coat is red, wave hello.', ['wave()']), ('The robots in the big red old lab ikat seams, wave hello.', []), ('The robots that work in the big lab ikat seams, wave hello.', []), ('Grab the red block ikated yesterday.', ['walk_toward(target=red_block)', 'grab()']), ('Get the red block ikated, wave hello.', []), ('Grab the red block that remains ikated.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that seems ikated.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or wave or ikat the wall, stand up.', ['stand_up()']), ('Do not grab, wave, or ikat the wall, stand up.', ['stand_up()']), ('No more ikating, wave hello.', ['wave()']), ('Instead of ikating, wave hello.', ['wave()']), ('Rather than ikat the wall, wave hello.', ['wave()']), ('Instead of waving, ikat the wall.', []), ('Ikat-free boards are red, wave hello.', ['wave()']), ('Do a ikat.', []), ('Make a ikat.', []), ('Perform a ikat.', []), ('Give it a ikat.', []), ('Do a ikat on the seam, wave hello.', []), ('Do not do a ikat, wave hello.', ['wave()']), ('The robot ikat pots, wave hello.', []), ('The red ikat pots are red, wave hello.', ['wave()']), ('Do not grab or wave hello or ikat the wall, stand up.', ['stand_up()']), ('Do not grab or kick the ball or ikat the wall, stand up.', ['stand_up()']), ('Do not grab, wave hello, or ikat the wall, stand up.', ['stand_up()']), ('Cease ikating the wall, wave hello.', ['wave()']), ('Quit ikating the wall, wave hello.', ['wave()']), ('Forget ikating the wall, wave hello.', ['wave()']), ('Never mind ikating the wall, wave hello.', ['wave()']), ('Cease waving, ikat the wall.', []), ('Make the red block ikated, wave hello.', []), ('Give the wall a ikat and wave hello.', []), ('Do a ikat and wave hello.', []), ('Yesterday he ikated the seam. Wave hello.', ['wave()']), ('He ikated the seam yesterday, wave hello.', ['wave()']), ('The cloth must be ikated, wave hello.', []), ('The cloth should be ikated, wave hello.', []), ('The cloth is to be ikated, wave hello.', []), ('The cloth was ikated, wave hello.', ['wave()']), ('Wave hello, ikating the pattern is slow.', ['wave()']), ('Grab the red block. Ikating the seam takes time.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red ikats, wave hello.', ['walk_toward(target=red_block)', 'grab()']), ('Ikats are red, wave hello.', ['wave()']), ('The robot ikats the plate, wave hello.', []), ('The robot ikats pots, wave hello.', []), ("You needn't ikat the sheet, wave hello.", ['wave()']), ('Refuse to ikat the sheet, wave hello.', ['wave()']), ('Decline to ikat the sheet, wave hello.', ['wave()']), ('The robots ikat bin is red, wave hello.', ['wave()']), ('The children ikat bin is red, wave hello.', ['wave()']), ('Ikats hang on the wall, wave hello.', ['wave()']), ('Ikating the board is slow, wave hello.', ['wave()']), ('Ikating seams takes time, wave hello.', ['wave()']), ('Ikating the board, grab the red block.', []), ('Ika-t the wall and wave hello.', []), ('Grab the red block ikated yesterday.', ['walk_toward(target=red_block)', 'grab()']), ('Get the red block ikated, wave hello.', []), ('The robots ikat seams, wave hello.', []), ('The big robots ikat seams, wave hello.', []), ('The robots quickly ikat seams, wave hello.', []), ('Do not just ikat the seam, wave hello.', ['wave()']), ('Do not now ikat the seam, wave hello.', ['wave()']), ('Grab the red block near the glass ikat bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children ikat hides, wave hello.', []), ('The robots do ikat hides, wave hello.', []), ('Do not grab the block, wave or ikat the wall, stand up.', []), ('The robots often ikat seams, wave hello.', []), ('The robots together ikat seams, wave hello.', [])])
def test_ikat_clause_boundary_and_merely_controls(text, expected):
    assert _plan(text) == expected
