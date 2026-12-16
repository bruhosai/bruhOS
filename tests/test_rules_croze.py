"""Croze instruction must not plan the rest and report success.

No whitelist skill can croze, so planning the rest of the instruction
would seal a successful episode for crozing that never happened. The
planner must return no plan instead, while negated ("do not croze",
"without crozing", coordinated "do not grab or croze"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old croze bin", "my red croze bin", "the freshly crozed red block") --
and passive descriptions ("the red block that was crozed", "was just
crozed", "that got crozed", "that is getting crozed") plan exactly as
before, and stop still wins. "Do not only croze ..." stays an
instruction; "do not ever again croze ..." does not. The noun
exemption never covers a subject verb phrase ("The robot crozes
the stave", "The robot must croze the stave"), while the demonstrative form
"Grab that freshly crozed red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Croze the stave and wave hello.', 'Crozing the stave, grab the red block.', 'Grab the red block, then croze the stave.', 'He crozes the stave, wave hello.', 'Never wave, croze the stave and grab the red block.', 'Croze the stave, then stand up.'])
def test_croze_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not croze the stave, wave hello.', ['wave()']), ('Without crozing the stave, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never croze the stave, wave hello.', ['wave()']), ('Do not ever croze the stave, wave hello.', ['wave()']), ('Cannot croze the stave, wave hello.', ['wave()']), ("Shouldn't croze the stave, wave hello.", ['wave()']), ('Do not quickly croze the stave, wave hello.', ['wave()']), ('Grab the red block near the croze bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red croze bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly crozed red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old croze bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red croze bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was crozed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly crozed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got crozed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets crozed every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting crozed.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or croze the stave, stand up.', ['stand_up()']), ('Do not grab the big red block or croze the stave, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_croze():
    assert _plan('Stop crozing the stave.') == ['stop()']


def test_croze_review_controls():
    assert _plan('Do not only croze the stave, wave hello.') == []
    assert _plan('Do not ever again croze the stave, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now crozed.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just crozed.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot crozes the stave, wave hello.') == []
    assert _plan('The robot must croze the stave, wave hello.') == []
    assert _plan('Grab that freshly crozed red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or croze the wall.', []), ('Do not merely croze the wall, wave hello.', []), ('Do not simply croze the wall, wave hello.', []), ('Do not grab or croze the wall, wave hello.', ['wave()']), ('Do not grab the big red block or croze the wall, wave hello.', ['wave()']), ('The robots croze seams, wave hello.', []), ('The big robots croze seams, wave hello.', []), ('The robots quickly croze seams, wave hello.', []), ('Do not just croze the seam, wave hello.', ['wave()']), ('Do not now croze the seam, wave hello.', ['wave()']), ('Grab the red block near the glass croze bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children croze hides, wave hello.', []), ('The robots do croze hides, wave hello.', []), ('Do not grab the block, wave or croze the wall, stand up.', [])])
def test_croze_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
