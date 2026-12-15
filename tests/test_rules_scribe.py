"""Scribe instruction must not plan the rest and report success.

No whitelist skill can scribe, so planning the rest of the instruction
would seal a successful episode for scribing that never happened. The
planner must return no plan instead, while negated ("do not scribe",
"without scribing", coordinated "do not grab or scribe"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old scribe bin", "my red scribe bin", "the freshly scribed red block") --
and passive descriptions ("the red block that was scribed", "was just
scribed", "that got scribed", "that is getting scribed") plan exactly as
before, and stop still wins. "Do not only scribe ..." stays an
instruction; "do not ever again scribe ..." does not. The noun
exemption never covers a subject verb phrase ("The robot scribes
the board", "The robot must scribe the board"), while the demonstrative form
"Grab that freshly scribed red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Scribe the board and wave hello.', 'Scribing the board, grab the red block.', 'Grab the red block, then scribe the board.', 'He scribes the board, wave hello.', 'Never wave, scribe the board and grab the red block.', 'Scribe the board, then stand up.'])
def test_scribe_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not scribe the board, wave hello.', ['wave()']), ('Without scribing the board, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never scribe the board, wave hello.', ['wave()']), ('Do not ever scribe the board, wave hello.', ['wave()']), ('Cannot scribe the board, wave hello.', ['wave()']), ("Shouldn't scribe the board, wave hello.", ['wave()']), ('Do not quickly scribe the board, wave hello.', ['wave()']), ('Grab the red block near the scribe bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red scribe bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly scribed red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old scribe bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red scribe bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was scribed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly scribed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got scribed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets scribed every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting scribed.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or scribe the board, stand up.', ['stand_up()']), ('Do not grab the big red block or scribe the board, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_scribe():
    assert _plan('Stop scribing the board.') == ['stop()']


def test_scribe_review_controls():
    assert _plan('Do not only scribe the board, wave hello.') == []
    assert _plan('Do not ever again scribe the board, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now scribed.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just scribed.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot scribes the board, wave hello.') == []
    assert _plan('The robot must scribe the board, wave hello.') == []
    assert _plan('Grab that freshly scribed red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or scribe the wall.', []), ('Do not merely scribe the wall, wave hello.', []), ('Do not simply scribe the wall, wave hello.', []), ('Do not grab or scribe the wall, wave hello.', ['wave()']), ('Do not grab the big red block or scribe the wall, wave hello.', ['wave()']), ('The robots scribe seams, wave hello.', []), ('The big robots scribe seams, wave hello.', []), ('The robots quickly scribe seams, wave hello.', []), ('Do not just scribe the seam, wave hello.', ['wave()']), ('Do not now scribe the seam, wave hello.', ['wave()']), ('Grab the red block near the glass scribe bin.', ['walk_toward(target=red_block)', 'grab()'])])
def test_scribe_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
