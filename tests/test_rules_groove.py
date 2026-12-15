"""Groove instruction must not plan the rest and report success.

No whitelist skill can groove, so planning the rest of the instruction
would seal a successful episode for grooving that never happened. The
planner must return no plan instead, while negated ("do not groove",
"without grooving", coordinated "do not grab or groove"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old groove bin", "my red groove bin", "the freshly grooved red block") --
and passive descriptions ("the red block that was grooved", "was just
grooved", "that got grooved", "that is getting grooved") plan exactly as
before, and stop still wins. "Do not only groove ..." stays an
instruction; "do not ever again groove ..." does not. The noun
exemption never covers a subject verb phrase ("The robot grooves
the board", "The robot must groove the board"), while the demonstrative form
"Grab that freshly grooved red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Groove the board and wave hello.', 'Grooving the board, grab the red block.', 'Grab the red block, then groove the board.', 'He grooves the board, wave hello.', 'Never wave, groove the board and grab the red block.', 'Groove the board, then stand up.'])
def test_groove_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not groove the board, wave hello.', ['wave()']), ('Without grooving the board, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never groove the board, wave hello.', ['wave()']), ('Do not ever groove the board, wave hello.', ['wave()']), ('Cannot groove the board, wave hello.', ['wave()']), ("Shouldn't groove the board, wave hello.", ['wave()']), ('Do not quickly groove the board, wave hello.', ['wave()']), ('Grab the red block near the groove bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red groove bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly grooved red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old groove bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red groove bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was grooved.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly grooved.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got grooved.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets grooved every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting grooved.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or groove the board, stand up.', ['stand_up()']), ('Do not grab the big red block or groove the board, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_groove():
    assert _plan('Stop grooving the board.') == ['stop()']


def test_groove_review_controls():
    assert _plan('Do not only groove the board, wave hello.') == []
    assert _plan('Do not ever again groove the board, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now grooved.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just grooved.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot grooves the board, wave hello.') == []
    assert _plan('The robot must groove the board, wave hello.') == []
    assert _plan('Grab that freshly grooved red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or groove the wall.', []), ('Do not merely groove the wall, wave hello.', []), ('Do not simply groove the wall, wave hello.', []), ('Do not grab or groove the wall, wave hello.', ['wave()']), ('Do not grab the big red block or groove the wall, wave hello.', ['wave()']), ('The robots groove seams, wave hello.', []), ('The big robots groove seams, wave hello.', []), ('The robots quickly groove seams, wave hello.', []), ('Do not just groove the seam, wave hello.', ['wave()']), ('Do not now groove the seam, wave hello.', ['wave()']), ('Grab the red block near the glass groove bin.', ['walk_toward(target=red_block)', 'grab()'])])
def test_groove_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
