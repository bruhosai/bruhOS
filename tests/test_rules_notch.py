"""Notch instruction must not plan the rest and report success.

No whitelist skill can notch, so planning the rest of the instruction
would seal a successful episode for notching that never happened. The
planner must return no plan instead, while negated ("do not notch",
"without notching", coordinated "do not grab or notch"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old notch bin", "my red notch bin", "the freshly notched red block") --
and passive descriptions ("the red block that was notched", "was just
notched", "that got notched", "that is getting notched") plan exactly as
before, and stop still wins. "Do not only notch ..." stays an
instruction; "do not ever again notch ..." does not. The noun
exemption never covers a subject verb phrase ("The robot notches
the board", "The robot must notch the board"), while the demonstrative form
"Grab that freshly notched red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Notch the board and wave hello.', 'Notching the board, grab the red block.', 'Grab the red block, then notch the board.', 'He notches the board, wave hello.', 'Never wave, notch the board and grab the red block.', 'Notch the board, then stand up.'])
def test_notch_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not notch the board, wave hello.', ['wave()']), ('Without notching the board, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never notch the board, wave hello.', ['wave()']), ('Do not ever notch the board, wave hello.', ['wave()']), ('Cannot notch the board, wave hello.', ['wave()']), ("Shouldn't notch the board, wave hello.", ['wave()']), ('Do not quickly notch the board, wave hello.', ['wave()']), ('Grab the red block near the notch bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red notch bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly notched red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old notch bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red notch bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was notched.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly notched.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got notched.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets notched every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting notched.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or notch the board, stand up.', ['stand_up()']), ('Do not grab the big red block or notch the board, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_notch():
    assert _plan('Stop notching the board.') == ['stop()']


def test_notch_review_controls():
    assert _plan('Do not only notch the board, wave hello.') == []
    assert _plan('Do not ever again notch the board, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now notched.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just notched.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot notches the board, wave hello.') == []
    assert _plan('The robot must notch the board, wave hello.') == []
    assert _plan('Grab that freshly notched red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or notch the wall.', []), ('Do not merely notch the wall, wave hello.', []), ('Do not simply notch the wall, wave hello.', []), ('Do not grab or notch the wall, wave hello.', ['wave()']), ('Do not grab the big red block or notch the wall, wave hello.', ['wave()']), ('The robots notch seams, wave hello.', []), ('The big robots notch seams, wave hello.', []), ('The robots quickly notch seams, wave hello.', []), ('Do not just notch the seam, wave hello.', ['wave()']), ('Do not now notch the seam, wave hello.', ['wave()']), ('Grab the red block near the glass notch bin.', ['walk_toward(target=red_block)', 'grab()'])])
def test_notch_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
