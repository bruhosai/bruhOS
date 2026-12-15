"""Oversew instruction must not plan the rest and report success.

No whitelist skill can oversew, so planning the rest of the instruction
would seal a successful episode for oversewing that never happened. The
planner must return no plan instead, while negated ("do not oversew",
"without oversewing", coordinated "do not grab or oversew"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old oversew bin", "my red oversew bin", "the freshly oversewn red block") --
and passive descriptions ("the red block that was oversewn", "was just
oversewn", "that got oversewn", "that is getting oversewn") plan exactly as
before, and stop still wins. "Do not only oversew ..." stays an
instruction; "do not ever again oversew ..." does not. The noun
exemption never covers a subject verb phrase ("The robot oversews
the seam", "The robot must oversew the seam"), while the demonstrative form
"Grab that freshly oversewn red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Oversew the seam and wave hello.', 'Oversewing the seam, grab the red block.', 'Grab the red block, then oversew the seam.', 'He oversews the seam, wave hello.', 'Never wave, oversew the seam and grab the red block.', 'Oversew the seam, then stand up.'])
def test_oversew_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not oversew the seam, wave hello.', ['wave()']), ('Without oversewing the seam, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never oversew the seam, wave hello.', ['wave()']), ('Do not ever oversew the seam, wave hello.', ['wave()']), ('Cannot oversew the seam, wave hello.', ['wave()']), ("Shouldn't oversew the seam, wave hello.", ['wave()']), ('Do not quickly oversew the seam, wave hello.', ['wave()']), ('Grab the red block near the oversew bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red oversew bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly oversewn red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old oversew bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red oversew bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was oversewn.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly oversewn.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got oversewn.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets oversewn every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting oversewn.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or oversew the seam, stand up.', ['stand_up()']), ('Do not grab the big red block or oversew the seam, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_oversew():
    assert _plan('Stop oversewing the seam.') == ['stop()']


def test_oversew_review_controls():
    assert _plan('Do not only oversew the seam, wave hello.') == []
    assert _plan('Do not ever again oversew the seam, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now oversewn.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just oversewn.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot oversews the seam, wave hello.') == []
    assert _plan('The robot must oversew the seam, wave hello.') == []
    assert _plan('Grab that freshly oversewn red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or oversew the wall.', []), ('Do not merely oversew the wall, wave hello.', []), ('Do not simply oversew the wall, wave hello.', []), ('Do not solely oversew the wall, wave hello.', []), ('Do not grab or oversew the wall, wave hello.', ['wave()']), ('Do not grab the big red block or oversew the wall, wave hello.', ['wave()']), ('The robots oversew seams, wave hello.', []), ('The big robots oversew seams, wave hello.', []), ('The robots quickly oversew seams, wave hello.', []), ('Do not just oversew the seam, wave hello.', ['wave()']), ('Do not now oversew the seam, wave hello.', ['wave()']), ('Grab the red block near the glass oversew bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children oversew hides, wave hello.', []), ('The robots do oversew hides, wave hello.', []), ('Do not grab the block, wave or oversew the wall, stand up.', [])])
def test_oversew_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or oversew the wall.', []), ('Do not merely oversew the wall, wave hello.', []), ('Do not simply oversew the wall, wave hello.', []), ('Do not solely oversew the wall, wave hello.', []), ('Do not grab or oversew the wall, wave hello.', ['wave()']), ('Do not grab the big red block or oversew the wall, wave hello.', ['wave()']), ('Grab the red block, neither wave nor oversew the wall.', ['walk_toward(target=red_block)', 'grab()']), ('Refrain from oversewing the wall, wave hello.', ['wave()']), ('Avoid oversewing the wall, wave hello.', ['wave()']), ('Skip oversewing the wall, wave hello.', ['wave()']), ('The robots oversew seams, wave hello.', []), ('The big robots oversew seams, wave hello.', []), ('The robots quickly oversew seams, wave hello.', []), ('Do not just oversew the seam, wave hello.', ['wave()']), ('Do not now oversew the seam, wave hello.', ['wave()']), ('Grab the red block near the glass oversew bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children oversew hides, wave hello.', []), ('The robots do oversew hides, wave hello.', []), ('Do not grab the block, wave or oversew the wall, stand up.', []), ('The robots often oversew seams, wave hello.', []), ('The robots together oversew seams, wave hello.', [])])
def test_oversew_clause_boundary_and_merely_controls(text, expected):
    assert _plan(text) == expected


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or oversew the wall.', []), ('Do not merely oversew the wall, wave hello.', []), ('Do not simply oversew the wall, wave hello.', []), ('Do not solely oversew the wall, wave hello.', []), ('Do not grab or oversew the wall, wave hello.', ['wave()']), ('Do not grab the big red block or oversew the wall, wave hello.', ['wave()']), ('Grab the red block, neither wave nor oversew the wall.', ['walk_toward(target=red_block)', 'grab()']), ('Refrain from oversewing the wall, wave hello.', ['wave()']), ('Avoid oversewing the wall, wave hello.', ['wave()']), ('Skip oversewing the wall, wave hello.', ['wave()']), ('The robots in the lab oversew seams, wave hello.', []), ('The robots that work oversew seams, wave hello.', []), ('The police oversew trays, wave hello.', []), ('The alumni oversew trays, wave hello.', []), ('Do not grab the big red block near the blue box or oversew the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly oversewed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently oversewed.', ['walk_toward(target=red_block)', 'grab()']), ('Oversewing is slow, wave hello.', ['wave()']), ('Oversew bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the oversews.', ['walk_toward(target=red_block)', 'grab()']), ('Get the interlining oversewed, wave hello.', []), ('Do a oversew wave.', []), ('Do not grab and oversew the wall, wave hello.', ['wave()']), ('Do not under any circumstances oversew the wall, wave hello.', ['wave()']), ('Ov ersew the wall and wave hello.', []), ('Do not ov ersew the wall, wave hello.', ['wave()']), ('Grab the red block and use the oversew on it.', []), ('Grab the red block and apply the oversew to it.', []), ('Wave hello and pour the oversew on the block.', []), ('Grab the red block near the oversew on the table.', ['walk_toward(target=red_block)', 'grab()']), ('Oversew is slow, wave hello.', ['wave()']), ('Oversew coat is red, wave hello.', ['wave()']), ('The robots in the big red old lab oversew seams, wave hello.', []), ('The robots that work in the big lab oversew seams, wave hello.', []), ('Grab the red block oversewed yesterday.', ['walk_toward(target=red_block)', 'grab()']), ('Get the red block oversewed, wave hello.', []), ('Grab the red block that remains oversewed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that seems oversewed.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or wave or oversew the wall, stand up.', ['stand_up()']), ('Do not grab, wave, or oversew the wall, stand up.', ['stand_up()']), ('No more oversewing, wave hello.', ['wave()']), ('Instead of oversewing, wave hello.', ['wave()']), ('Rather than oversew the wall, wave hello.', ['wave()']), ('Instead of waving, oversew the wall.', []), ('Oversew-free boards are red, wave hello.', ['wave()']), ('Oversewing the board is slow, wave hello.', ['wave()']), ('Oversewing seams takes time, wave hello.', ['wave()']), ('Oversewing the board, grab the red block.', []), ('Ove-rsew the wall and wave hello.', []), ('Grab the red block oversewn yesterday.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block oversewed yesterday.', ['walk_toward(target=red_block)', 'grab()']), ('Get the red block oversewn, wave hello.', []), ('Get the red block oversewed, wave hello.', []), ('The robots oversew seams, wave hello.', []), ('The big robots oversew seams, wave hello.', []), ('The robots quickly oversew seams, wave hello.', []), ('Do not just oversew the seam, wave hello.', ['wave()']), ('Do not now oversew the seam, wave hello.', ['wave()']), ('Grab the red block near the glass oversew bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children oversew hides, wave hello.', []), ('The robots do oversew hides, wave hello.', []), ('Do not grab the block, wave or oversew the wall, stand up.', []), ('The robots often oversew seams, wave hello.', []), ('The robots together oversew seams, wave hello.', [])])
def test_oversew_clause_boundary_and_merely_controls_v2(text, expected):
    assert _plan(text) == expected
