"""Distemper instruction must not plan the rest and report success.

No whitelist skill can distemper, so planning the rest of the instruction
would seal a successful episode for distempering that never happened. The
planner must return no plan instead, while negated ("do not distemper",
"without distempering", coordinated "do not grab or distemper"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old distemper bin", "my red distemper bin", "the freshly distempered red block") --
and passive descriptions ("the red block that was distempered", "was just
distempered", "that got distempered", "that is getting distempered") plan exactly as
before, and stop still wins. "Do not only distemper ..." stays an
instruction; "do not ever again distemper ..." does not. The noun
exemption never covers a subject verb phrase ("The robot distempers
the wall", "The robot must distemper the wall"), while the demonstrative form
"Grab that freshly distempered red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Distemper the wall and wave hello.', 'Distempering the wall, grab the red block.', 'Grab the red block, then distemper the wall.', 'He distempers the wall, wave hello.', 'Never wave, distemper the wall and grab the red block.', 'Distemper the wall, then stand up.'])
def test_distemper_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not distemper the wall, wave hello.', ['wave()']), ('Without distempering the wall, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never distemper the wall, wave hello.', ['wave()']), ('Do not ever distemper the wall, wave hello.', ['wave()']), ('Cannot distemper the wall, wave hello.', ['wave()']), ("Shouldn't distemper the wall, wave hello.", ['wave()']), ('Do not quickly distemper the wall, wave hello.', ['wave()']), ('Grab the red block near the distemper bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red distemper bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly distempered red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old distemper bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red distemper bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was distempered.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly distempered.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got distempered.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets distempered every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting distempered.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or distemper the wall, stand up.', ['stand_up()']), ('Do not grab the big red block or distemper the wall, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_distemper():
    assert _plan('Stop distempering the wall.') == ['stop()']


def test_distemper_review_controls():
    assert _plan('Do not only distemper the wall, wave hello.') == []
    assert _plan('Do not ever again distemper the wall, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now distempered.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just distempered.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot distempers the wall, wave hello.') == []
    assert _plan('The robot must distemper the wall, wave hello.') == []
    assert _plan('Grab that freshly distempered red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or distemper the wall.', []), ('Do not merely distemper the wall, wave hello.', []), ('Do not simply distemper the wall, wave hello.', []), ('Do not solely distemper the wall, wave hello.', []), ('Grab the red block, neither wave nor distemper the wall.', ['wave()']), ('Refrain from distempering the wall, wave hello.', ['wave()']), ('Avoid distempering the wall, wave hello.', ['wave()']), ('Skip distempering the wall, wave hello.', ['wave()']), ('The robots in the lab distemper seams, wave hello.', []), ('The robots that work distemper seams, wave hello.', []), ('The police distemper trays, wave hello.', []), ('The alumni distemper trays, wave hello.', []), ('Do not grab the big red block near the blue box or distemper the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly distempered.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently distempered.', ['walk_toward(target=red_block)', 'grab()']), ('Distempering is slow, wave hello.', ['wave()']), ('Distemper bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('The robots distemper seams, wave hello.', []), ('The big robots distemper seams, wave hello.', []), ('The robots quickly distemper seams, wave hello.', []), ('Do not just distemper the seam, wave hello.', ['wave()']), ('Do not now distemper the seam, wave hello.', ['wave()']), ('Grab the red block near the glass distemper bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children distemper hides, wave hello.', []), ('The robots do distemper hides, wave hello.', []), ('Do not grab the block, wave or distemper the wall, stand up.', []), ('The robots often distemper seams, wave hello.', []), ('The robots together distemper seams, wave hello.', [])])
def test_distemper_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or distemper the wall.', []), ('Do not merely distemper the wall, wave hello.', []), ('Do not simply distemper the wall, wave hello.', []), ('Do not solely distemper the wall, wave hello.', []), ('Do not grab or distemper the wall, wave hello.', ['wave()']), ('Do not grab the big red block or distemper the wall, wave hello.', ['wave()']), ('Grab the red block, neither wave nor distemper the wall.', ['walk_toward(target=red_block)', 'grab()']), ('Refrain from distempering the wall, wave hello.', ['wave()']), ('Avoid distempering the wall, wave hello.', ['wave()']), ('Skip distempering the wall, wave hello.', ['wave()']), ('The robots in the lab distemper seams, wave hello.', []), ('The robots that work distemper seams, wave hello.', []), ('The police distemper trays, wave hello.', []), ('The alumni distemper trays, wave hello.', []), ('Do not grab the big red block near the blue box or distemper the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly distempered.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently distempered.', ['walk_toward(target=red_block)', 'grab()']), ('Distempering is slow, wave hello.', ['wave()']), ('Distemper bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the distempers.', ['walk_toward(target=red_block)', 'grab()']), ('Get the interlining distempered, wave hello.', []), ('Do a distemper wave.', []), ('Do not grab and distemper the wall, wave hello.', ['wave()']), ('Do not under any circumstances distemper the wall, wave hello.', ['wave()']), ('Di stemper the wall and wave hello.', []), ('Do not di stemper the wall, wave hello.', ['wave()']), ('Grab the red block and use the distemper on it.', []), ('Grab the red block and apply the distemper to it.', []), ('Wave hello and pour the distemper on the block.', []), ('Grab the red block near the distemper on the table.', ['walk_toward(target=red_block)', 'grab()']), ('Distemper is slow, wave hello.', ['wave()']), ('Distemper coat is red, wave hello.', ['wave()']), ('The robots in the big red old lab distemper seams, wave hello.', []), ('The robots that work in the big lab distemper seams, wave hello.', []), ('Grab the red block distempered yesterday.', ['walk_toward(target=red_block)', 'grab()']), ('Get the red block distempered, wave hello.', []), ('Grab the red block that remains distempered.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that seems distempered.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or wave or distemper the wall, stand up.', ['stand_up()']), ('Do not grab, wave, or distemper the wall, stand up.', ['stand_up()']), ('No more distempering, wave hello.', ['wave()']), ('Instead of distempering, wave hello.', ['wave()']), ('Rather than distemper the wall, wave hello.', ['wave()']), ('Instead of waving, distemper the wall.', []), ('Distemper-free boards are red, wave hello.', ['wave()']), ('Do a distemper.', []), ('Make a distemper.', []), ('Perform a distemper.', []), ('Give it a distemper.', []), ('Do a distemper on the seam, wave hello.', []), ('Do not do a distemper, wave hello.', ['wave()']), ('The robot distemper pots, wave hello.', []), ('The red distemper pots are red, wave hello.', ['wave()']), ('Do not grab or wave hello or distemper the wall, stand up.', ['stand_up()']), ('Do not grab or kick the ball or distemper the wall, stand up.', ['stand_up()']), ('Do not grab, wave hello, or distemper the wall, stand up.', ['stand_up()']), ('Distempering the board is slow, wave hello.', ['wave()']), ('Distempering seams takes time, wave hello.', ['wave()']), ('Distempering the board, grab the red block.', []), ('Dis-temper the wall and wave hello.', []), ('Grab the red block distempered yesterday.', ['walk_toward(target=red_block)', 'grab()']), ('Get the red block distempered, wave hello.', []), ('The robots distemper seams, wave hello.', []), ('The big robots distemper seams, wave hello.', []), ('The robots quickly distemper seams, wave hello.', []), ('Do not just distemper the seam, wave hello.', ['wave()']), ('Do not now distemper the seam, wave hello.', ['wave()']), ('Grab the red block near the glass distemper bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children distemper hides, wave hello.', []), ('The robots do distemper hides, wave hello.', []), ('Do not grab the block, wave or distemper the wall, stand up.', []), ('The robots often distemper seams, wave hello.', []), ('The robots together distemper seams, wave hello.', [])])
def test_distemper_clause_boundary_and_merely_controls(text, expected):
    assert _plan(text) == expected
