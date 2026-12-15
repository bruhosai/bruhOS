"""Rotogravure instruction must not plan the rest and report success.

No whitelist skill can rotogravure, so planning the rest of the instruction
would seal a successful episode for rotogravuring that never happened. The
planner must return no plan instead, while negated ("do not rotogravure",
"without rotogravuring", coordinated "do not grab or rotogravure"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old rotogravure bin", "my red rotogravure bin", "the freshly rotogravured red block") --
and passive descriptions ("the red block that was rotogravured", "was just
rotogravured", "that got rotogravured", "that is getting rotogravured") plan exactly as
before, and stop still wins. "Do not only rotogravure ..." stays an
instruction; "do not ever again rotogravure ..." does not. The noun
exemption never covers a subject verb phrase ("The robot rotogravures
the plate", "The robot must rotogravure the plate"), while the demonstrative form
"Grab that freshly rotogravured red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Rotogravure the plate and wave hello.', 'Rotogravuring the plate, grab the red block.', 'Grab the red block, then rotogravure the plate.', 'He rotogravures the plate, wave hello.', 'Never wave, rotogravure the plate and grab the red block.', 'Rotogravure the plate, then stand up.'])
def test_rotogravure_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not rotogravure the plate, wave hello.', ['wave()']), ('Without rotogravuring the plate, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never rotogravure the plate, wave hello.', ['wave()']), ('Do not ever rotogravure the plate, wave hello.', ['wave()']), ('Cannot rotogravure the plate, wave hello.', ['wave()']), ("Shouldn't rotogravure the plate, wave hello.", ['wave()']), ('Do not quickly rotogravure the plate, wave hello.', ['wave()']), ('Grab the red block near the rotogravure bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red rotogravure bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly rotogravured red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old rotogravure bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red rotogravure bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was rotogravured.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly rotogravured.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got rotogravured.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets rotogravured every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting rotogravured.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or rotogravure the plate, stand up.', ['stand_up()']), ('Do not grab the big red block or rotogravure the plate, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_rotogravure():
    assert _plan('Stop rotogravuring the plate.') == ['stop()']


def test_rotogravure_review_controls():
    assert _plan('Do not only rotogravure the plate, wave hello.') == []
    assert _plan('Do not ever again rotogravure the plate, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now rotogravured.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just rotogravured.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot rotogravures the plate, wave hello.') == []
    assert _plan('The robot must rotogravure the plate, wave hello.') == []
    assert _plan('Grab that freshly rotogravured red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or rotogravure the wall.', []), ('Do not merely rotogravure the wall, wave hello.', []), ('Do not simply rotogravure the wall, wave hello.', []), ('Do not solely rotogravure the wall, wave hello.', []), ('Grab the red block, neither wave nor rotogravure the wall.', ['wave()']), ('Refrain from rotogravuring the wall, wave hello.', ['wave()']), ('Avoid rotogravuring the wall, wave hello.', ['wave()']), ('Skip rotogravuring the wall, wave hello.', ['wave()']), ('The robots in the lab rotogravure seams, wave hello.', []), ('The robots that work rotogravure seams, wave hello.', []), ('The police rotogravure trays, wave hello.', []), ('The alumni rotogravure trays, wave hello.', []), ('Do not grab the big red block near the blue box or rotogravure the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly rotogravured.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently rotogravured.', ['walk_toward(target=red_block)', 'grab()']), ('Rotogravuring is slow, wave hello.', ['wave()']), ('Rotogravure bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('The robots rotogravure seams, wave hello.', []), ('The big robots rotogravure seams, wave hello.', []), ('The robots quickly rotogravure seams, wave hello.', []), ('Do not just rotogravure the seam, wave hello.', ['wave()']), ('Do not now rotogravure the seam, wave hello.', ['wave()']), ('Grab the red block near the glass rotogravure bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children rotogravure hides, wave hello.', []), ('The robots do rotogravure hides, wave hello.', []), ('Do not grab the block, wave or rotogravure the wall, stand up.', []), ('The robots often rotogravure seams, wave hello.', []), ('The robots together rotogravure seams, wave hello.', []), ('Grab the red block near the rotogravures.', ['walk_toward(target=red_block)', 'grab()']), ('Get the interlining rotogravured, wave hello.', []), ('Do a rotogravure wave.', []), ('Do not grab and rotogravure the wall, wave hello.', ['wave()']), ('Do not under any circumstances rotogravure the wall, wave hello.', ['wave()']), ('Ro togravure the wall and wave hello.', []), ('Do not ro togravure the wall, wave hello.', ['wave()']), ('Grab the red block and use the rotogravure on it.', []), ('Grab the red block and apply the rotogravure to it.', []), ('Wave hello and pour the rotogravure on the block.', []), ('Grab the red block near the rotogravure on the table.', ['walk_toward(target=red_block)', 'grab()']), ('Rotogravure is slow, wave hello.', ['wave()']), ('Rotogravure coat is red, wave hello.', ['wave()']), ('The robots in the big red old lab rotogravure seams, wave hello.', []), ('The robots that work in the big lab rotogravure seams, wave hello.', []), ('Grab the red block rotogravured yesterday.', ['walk_toward(target=red_block)', 'grab()']), ('Get the red block rotogravured, wave hello.', []), ('Grab the red block that remains rotogravured.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that seems rotogravured.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or wave or rotogravure the wall, stand up.', ['stand_up()']), ('Do not grab, wave, or rotogravure the wall, stand up.', ['stand_up()']), ('No more rotogravuring, wave hello.', ['wave()']), ('Instead of rotogravuring, wave hello.', ['wave()']), ('Rather than rotogravure the wall, wave hello.', ['wave()']), ('Instead of waving, rotogravure the wall.', []), ('Rotogravure-free boards are red, wave hello.', ['wave()']), ('Rotogravuring the board is slow, wave hello.', ['wave()']), ('Rotogravuring seams takes time, wave hello.', ['wave()']), ('Rotogravuring the board, grab the red block.', []), ('Rot-ogravure the wall and wave hello.', []), ('Do a rotogravure.', []), ('Make a rotogravure.', []), ('Perform a rotogravure.', []), ('Give it a rotogravure.', []), ('Do a rotogravure on the seam, wave hello.', []), ('Do a quick rotogravure, wave hello.', []), ('Do not do a rotogravure, wave hello.', ['wave()']), ('Never give it a rotogravure, wave hello.', ['wave()']), ('Grab the rotogravure bin.', ['walk_toward(target=box)', 'grab()']), ('Make a rotogravure bin, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('The robot rotogravure pots, wave hello.', []), ('The robot rotogravure cloth, wave hello.', []), ('The big robot rotogravure pots, wave hello.', []), ('It rotogravure pots, wave hello.', []), ('The red rotogravure pots are red, wave hello.', ['wave()']), ('The rotogravure pots are red, wave hello.', ['wave()']), ('The robot rotogravure bin is red, wave hello.', ['wave()']), ('Do not grab or wave hello or rotogravure the wall, stand up.', ['stand_up()']), ('Do not grab or kick the ball or rotogravure the wall, stand up.', ['stand_up()']), ('Do not grab, wave hello, or rotogravure the wall, stand up.', ['stand_up()']), ('Do not grab, kick the ball, or rotogravure the wall, stand up.', ['stand_up()']), ('Do not grab or wave hello, rotogravure the wall.', [])])
def test_rotogravure_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
