"""Sprang instruction must not plan the rest and report success.

No whitelist skill can sprang, so planning the rest of the instruction
would seal a successful episode for spranging that never happened. The
planner must return no plan instead, while negated ("do not sprang",
"without spranging", coordinated "do not grab or sprang"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old sprang bin", "my red sprang bin", "the freshly spranged red block") --
and passive descriptions ("the red block that was spranged", "was just
spranged", "that got spranged", "that is getting spranged") plan exactly as
before, and stop still wins. "Do not only sprang ..." stays an
instruction; "do not ever again sprang ..." does not. The noun
exemption never covers a subject verb phrase ("The robot sprangs
the band", "The robot must sprang the band"), while the demonstrative form
"Grab that freshly spranged red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Sprang the band and wave hello.', 'Spranging the band, grab the red block.', 'Grab the red block, then sprang the band.', 'He sprangs the band, wave hello.', 'Never wave, sprang the band and grab the red block.', 'Sprang the band, then stand up.'])
def test_sprang_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not sprang the band, wave hello.', ['wave()']), ('Without spranging the band, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never sprang the band, wave hello.', ['wave()']), ('Do not ever sprang the band, wave hello.', ['wave()']), ('Cannot sprang the band, wave hello.', ['wave()']), ("Shouldn't sprang the band, wave hello.", ['wave()']), ('Do not quickly sprang the band, wave hello.', ['wave()']), ('Grab the red block near the sprang bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red sprang bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly spranged red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old sprang bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red sprang bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was spranged.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly spranged.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got spranged.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets spranged every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting spranged.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or sprang the band, stand up.', ['stand_up()']), ('Do not grab the big red block or sprang the band, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_sprang():
    assert _plan('Stop spranging the band.') == ['stop()']


def test_sprang_review_controls():
    assert _plan('Do not only sprang the band, wave hello.') == []
    assert _plan('Do not ever again sprang the band, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now spranged.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just spranged.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot sprangs the band, wave hello.') == []
    assert _plan('The robot must sprang the band, wave hello.') == []
    assert _plan('Grab that freshly spranged red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or sprang the wall.', []), ('Do not merely sprang the wall, wave hello.', []), ('Do not simply sprang the wall, wave hello.', []), ('Do not solely sprang the wall, wave hello.', []), ('Grab the red block, neither wave nor sprang the wall.', ['wave()']), ('Refrain from spranging the wall, wave hello.', ['wave()']), ('Avoid spranging the wall, wave hello.', ['wave()']), ('Skip spranging the wall, wave hello.', ['wave()']), ('The robots in the lab sprang seams, wave hello.', []), ('The robots that work sprang seams, wave hello.', []), ('The police sprang trays, wave hello.', []), ('The alumni sprang trays, wave hello.', []), ('Do not grab the big red block near the blue box or sprang the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly spranged.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently spranged.', ['walk_toward(target=red_block)', 'grab()']), ('Spranging is slow, wave hello.', ['wave()']), ('Sprang bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('The robots sprang seams, wave hello.', []), ('The big robots sprang seams, wave hello.', []), ('The robots quickly sprang seams, wave hello.', []), ('Do not just sprang the seam, wave hello.', ['wave()']), ('Do not now sprang the seam, wave hello.', ['wave()']), ('Grab the red block near the glass sprang bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children sprang hides, wave hello.', []), ('The robots do sprang hides, wave hello.', []), ('Do not grab the block, wave or sprang the wall, stand up.', []), ('The robots often sprang seams, wave hello.', []), ('The robots together sprang seams, wave hello.', []), ('Grab the red block near the sprangs.', ['walk_toward(target=red_block)', 'grab()']), ('Get the interlining spranged, wave hello.', []), ('Do a sprang wave.', []), ('Do not grab and sprang the wall, wave hello.', ['wave()']), ('Do not under any circumstances sprang the wall, wave hello.', ['wave()']), ('Sp rang the wall and wave hello.', []), ('Do not sp rang the wall, wave hello.', ['wave()']), ('Grab the red block and use the sprang on it.', []), ('Grab the red block and apply the sprang to it.', []), ('Wave hello and pour the sprang on the block.', []), ('Grab the red block near the sprang on the table.', ['walk_toward(target=red_block)', 'grab()']), ('Sprang is slow, wave hello.', ['wave()']), ('Sprang coat is red, wave hello.', ['wave()']), ('The robots in the big red old lab sprang seams, wave hello.', []), ('The robots that work in the big lab sprang seams, wave hello.', []), ('Grab the red block spranged yesterday.', ['walk_toward(target=red_block)', 'grab()']), ('Get the red block spranged, wave hello.', []), ('Grab the red block that remains spranged.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that seems spranged.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or wave or sprang the wall, stand up.', ['stand_up()']), ('Do not grab, wave, or sprang the wall, stand up.', ['stand_up()']), ('No more spranging, wave hello.', ['wave()']), ('Instead of spranging, wave hello.', ['wave()']), ('Rather than sprang the wall, wave hello.', ['wave()']), ('Instead of waving, sprang the wall.', []), ('Sprang-free boards are red, wave hello.', ['wave()']), ('Spranging the board is slow, wave hello.', ['wave()']), ('Spranging seams takes time, wave hello.', ['wave()']), ('Spranging the board, grab the red block.', []), ('Spr-ang the wall and wave hello.', [])])
def test_sprang_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
