"""Saggar instruction must not plan the rest and report success.

No whitelist skill can saggar, so planning the rest of the instruction
would seal a successful episode for saggaring that never happened. The
planner must return no plan instead, while negated ("do not saggar",
"without saggaring", coordinated "do not grab or saggar"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old saggar bin", "my red saggar bin", "the freshly saggared red block") --
and passive descriptions ("the red block that was saggared", "was just
saggared", "that got saggared", "that is getting saggared") plan exactly as
before, and stop still wins. "Do not only saggar ..." stays an
instruction; "do not ever again saggar ..." does not. The noun
exemption never covers a subject verb phrase ("The robot saggars
the pot", "The robot must saggar the pot"), while the demonstrative form
"Grab that freshly saggared red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Saggar the pot and wave hello.', 'Saggaring the pot, grab the red block.', 'Grab the red block, then saggar the pot.', 'He saggars the pot, wave hello.', 'Never wave, saggar the pot and grab the red block.', 'Saggar the pot, then stand up.'])
def test_saggar_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not saggar the pot, wave hello.', ['wave()']), ('Without saggaring the pot, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never saggar the pot, wave hello.', ['wave()']), ('Do not ever saggar the pot, wave hello.', ['wave()']), ('Cannot saggar the pot, wave hello.', ['wave()']), ("Shouldn't saggar the pot, wave hello.", ['wave()']), ('Do not quickly saggar the pot, wave hello.', ['wave()']), ('Grab the red block near the saggar bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red saggar bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly saggared red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old saggar bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red saggar bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was saggared.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly saggared.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got saggared.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets saggared every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting saggared.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or saggar the pot, stand up.', ['stand_up()']), ('Do not grab the big red block or saggar the pot, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_saggar():
    assert _plan('Stop saggaring the pot.') == ['stop()']


def test_saggar_review_controls():
    assert _plan('Do not only saggar the pot, wave hello.') == []
    assert _plan('Do not ever again saggar the pot, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now saggared.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just saggared.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot saggars the pot, wave hello.') == []
    assert _plan('The robot must saggar the pot, wave hello.') == []
    assert _plan('Grab that freshly saggared red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or saggar the wall.', []), ('Do not merely saggar the wall, wave hello.', []), ('Do not simply saggar the wall, wave hello.', []), ('Do not solely saggar the wall, wave hello.', []), ('Do not grab or saggar the wall, wave hello.', ['wave()']), ('Do not grab the big red block or saggar the wall, wave hello.', ['wave()']), ('The robots saggar seams, wave hello.', []), ('The big robots saggar seams, wave hello.', []), ('The robots quickly saggar seams, wave hello.', []), ('Do not just saggar the seam, wave hello.', ['wave()']), ('Do not now saggar the seam, wave hello.', ['wave()']), ('Grab the red block near the glass saggar bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children saggar hides, wave hello.', []), ('The robots do saggar hides, wave hello.', []), ('Do not grab the block, wave or saggar the wall, stand up.', [])])
def test_saggar_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or saggar the wall.', []), ('Do not merely saggar the wall, wave hello.', []), ('Do not simply saggar the wall, wave hello.', []), ('Do not solely saggar the wall, wave hello.', []), ('Do not grab or saggar the wall, wave hello.', ['wave()']), ('Do not grab the big red block or saggar the wall, wave hello.', ['wave()']), ('Grab the red block, neither wave nor saggar the wall.', ['walk_toward(target=red_block)', 'grab()']), ('Refrain from saggaring the wall, wave hello.', ['wave()']), ('Avoid saggaring the wall, wave hello.', ['wave()']), ('Skip saggaring the wall, wave hello.', ['wave()']), ('The robots saggar seams, wave hello.', []), ('The big robots saggar seams, wave hello.', []), ('The robots quickly saggar seams, wave hello.', []), ('Do not just saggar the seam, wave hello.', ['wave()']), ('Do not now saggar the seam, wave hello.', ['wave()']), ('Grab the red block near the glass saggar bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children saggar hides, wave hello.', []), ('The robots do saggar hides, wave hello.', []), ('Do not grab the block, wave or saggar the wall, stand up.', []), ('The robots often saggar seams, wave hello.', []), ('The robots together saggar seams, wave hello.', [])])
def test_saggar_clause_boundary_and_merely_controls(text, expected):
    assert _plan(text) == expected


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or saggar the wall.', []), ('Do not merely saggar the wall, wave hello.', []), ('Do not simply saggar the wall, wave hello.', []), ('Do not solely saggar the wall, wave hello.', []), ('Do not grab or saggar the wall, wave hello.', ['wave()']), ('Do not grab the big red block or saggar the wall, wave hello.', ['wave()']), ('Grab the red block, neither wave nor saggar the wall.', ['walk_toward(target=red_block)', 'grab()']), ('Refrain from saggaring the wall, wave hello.', ['wave()']), ('Avoid saggaring the wall, wave hello.', ['wave()']), ('Skip saggaring the wall, wave hello.', ['wave()']), ('The robots in the lab saggar seams, wave hello.', []), ('The robots that work saggar seams, wave hello.', []), ('The police saggar trays, wave hello.', []), ('The alumni saggar trays, wave hello.', []), ('Do not grab the big red block near the blue box or saggar the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly saggared.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently saggared.', ['walk_toward(target=red_block)', 'grab()']), ('Saggaring is slow, wave hello.', ['wave()']), ('Saggar bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the saggars.', ['walk_toward(target=red_block)', 'grab()']), ('Get the interlining saggared, wave hello.', []), ('Do a saggar wave.', []), ('Do not grab and saggar the wall, wave hello.', ['wave()']), ('Do not under any circumstances saggar the wall, wave hello.', ['wave()']), ('Sa ggar the wall and wave hello.', []), ('Do not sa ggar the wall, wave hello.', ['wave()']), ('Grab the red block and use the saggar on it.', []), ('Grab the red block and apply the saggar to it.', []), ('Wave hello and pour the saggar on the block.', []), ('Grab the red block near the saggar on the table.', ['walk_toward(target=red_block)', 'grab()']), ('Saggar is slow, wave hello.', ['wave()']), ('Saggar coat is red, wave hello.', ['wave()']), ('The robots in the big red old lab saggar seams, wave hello.', []), ('The robots that work in the big lab saggar seams, wave hello.', []), ('Grab the red block saggared yesterday.', ['walk_toward(target=red_block)', 'grab()']), ('Get the red block saggared, wave hello.', []), ('Grab the red block that remains saggared.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that seems saggared.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or wave or saggar the wall, stand up.', ['stand_up()']), ('Do not grab, wave, or saggar the wall, stand up.', ['stand_up()']), ('No more saggaring, wave hello.', ['wave()']), ('Instead of saggaring, wave hello.', ['wave()']), ('Rather than saggar the wall, wave hello.', ['wave()']), ('Instead of waving, saggar the wall.', []), ('Saggar-free boards are red, wave hello.', ['wave()']), ('Saggaring the board is slow, wave hello.', ['wave()']), ('Saggaring seams takes time, wave hello.', ['wave()']), ('Saggaring the board, grab the red block.', []), ('Sag-gar the wall and wave hello.', []), ('Grab the red block saggared yesterday.', ['walk_toward(target=red_block)', 'grab()']), ('Get the red block saggared, wave hello.', []), ('The robots saggar seams, wave hello.', []), ('The big robots saggar seams, wave hello.', []), ('The robots quickly saggar seams, wave hello.', []), ('Do not just saggar the seam, wave hello.', ['wave()']), ('Do not now saggar the seam, wave hello.', ['wave()']), ('Grab the red block near the glass saggar bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children saggar hides, wave hello.', []), ('The robots do saggar hides, wave hello.', []), ('Do not grab the block, wave or saggar the wall, stand up.', []), ('The robots often saggar seams, wave hello.', []), ('The robots together saggar seams, wave hello.', [])])
def test_saggar_clause_boundary_and_merely_controls_v2(text, expected):
    assert _plan(text) == expected
