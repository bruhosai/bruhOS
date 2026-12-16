"""Scabble instruction must not plan the rest and report success.

No whitelist skill can scabble, so planning the rest of the instruction
would seal a successful episode for scabbling that never happened. The
planner must return no plan instead, while negated ("do not scabble",
"without scabbling", coordinated "do not grab or scabble"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old scabble bin", "my red scabble bin", "the freshly scabbled red block") --
and passive descriptions ("the red block that was scabbled", "was just
scabbled", "that got scabbled", "that is getting scabbled") plan exactly as
before, and stop still wins. "Do not only scabble ..." stays an
instruction; "do not ever again scabble ..." does not. The noun
exemption never covers a subject verb phrase ("The robot scabbles
the stone", "The robot must scabble the stone"), while the demonstrative form
"Grab that freshly scabbled red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Scabble the stone and wave hello.', 'Scabbling the stone, grab the red block.', 'Grab the red block, then scabble the stone.', 'He scabbles the stone, wave hello.', 'Never wave, scabble the stone and grab the red block.', 'Scabble the stone, then stand up.'])
def test_scabble_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not scabble the stone, wave hello.', ['wave()']), ('Without scabbling the stone, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never scabble the stone, wave hello.', ['wave()']), ('Do not ever scabble the stone, wave hello.', ['wave()']), ('Cannot scabble the stone, wave hello.', ['wave()']), ("Shouldn't scabble the stone, wave hello.", ['wave()']), ('Do not quickly scabble the stone, wave hello.', ['wave()']), ('Grab the red block near the scabble bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red scabble bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly scabbled red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old scabble bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red scabble bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was scabbled.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly scabbled.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got scabbled.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets scabbled every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting scabbled.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or scabble the stone, stand up.', ['stand_up()']), ('Do not grab the big red block or scabble the stone, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_scabble():
    assert _plan('Stop scabbling the stone.') == ['stop()']


def test_scabble_review_controls():
    assert _plan('Do not only scabble the stone, wave hello.') == []
    assert _plan('Do not ever again scabble the stone, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now scabbled.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just scabbled.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot scabbles the stone, wave hello.') == []
    assert _plan('The robot must scabble the stone, wave hello.') == []
    assert _plan('Grab that freshly scabbled red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or scabble the wall.', []), ('Do not merely scabble the wall, wave hello.', []), ('Do not simply scabble the wall, wave hello.', []), ('Do not grab or scabble the wall, wave hello.', ['wave()']), ('Do not grab the big red block or scabble the wall, wave hello.', ['wave()']), ('The robots scabble seams, wave hello.', []), ('The big robots scabble seams, wave hello.', []), ('The robots quickly scabble seams, wave hello.', []), ('Do not just scabble the seam, wave hello.', ['wave()']), ('Do not now scabble the seam, wave hello.', ['wave()']), ('Grab the red block near the glass scabble bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children scabble hides, wave hello.', []), ('The robots do scabble hides, wave hello.', []), ('Do not grab the block, wave or scabble the wall, stand up.', [])])
def test_scabble_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
