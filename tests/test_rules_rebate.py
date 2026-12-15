"""Rebate instruction must not plan the rest and report success.

No whitelist skill can rebate, so planning the rest of the instruction
would seal a successful episode for rebating that never happened. The
planner must return no plan instead, while negated ("do not rebate",
"without rebating", coordinated "do not grab or rebate"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old rebate bin", "my red rebate bin", "the freshly rebated red block") --
and passive descriptions ("the red block that was rebated", "was just
rebated", "that got rebated", "that is getting rebated") plan exactly as
before, and stop still wins. "Do not only rebate ..." stays an
instruction; "do not ever again rebate ..." does not. The noun
exemption never covers a subject verb phrase ("The robot rebates
the board", "The robot must rebate the board"), while the demonstrative form
"Grab that freshly rebated red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Rebate the board and wave hello.', 'Rebating the board, grab the red block.', 'Grab the red block, then rebate the board.', 'He rebates the board, wave hello.', 'Never wave, rebate the board and grab the red block.', 'Rebate the board, then stand up.'])
def test_rebate_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not rebate the board, wave hello.', ['wave()']), ('Without rebating the board, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never rebate the board, wave hello.', ['wave()']), ('Do not ever rebate the board, wave hello.', ['wave()']), ('Cannot rebate the board, wave hello.', ['wave()']), ("Shouldn't rebate the board, wave hello.", ['wave()']), ('Do not quickly rebate the board, wave hello.', ['wave()']), ('Grab the red block near the rebate bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red rebate bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly rebated red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old rebate bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red rebate bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was rebated.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly rebated.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got rebated.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets rebated every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting rebated.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or rebate the board, stand up.', ['stand_up()']), ('Do not grab the big red block or rebate the board, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_rebate():
    assert _plan('Stop rebating the board.') == ['stop()']


def test_rebate_review_controls():
    assert _plan('Do not only rebate the board, wave hello.') == []
    assert _plan('Do not ever again rebate the board, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now rebated.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just rebated.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot rebates the board, wave hello.') == []
    assert _plan('The robot must rebate the board, wave hello.') == []
    assert _plan('Grab that freshly rebated red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or rebate the wall.', []), ('Do not merely rebate the wall, wave hello.', []), ('Do not simply rebate the wall, wave hello.', []), ('Do not grab or rebate the wall, wave hello.', ['wave()']), ('Do not grab the big red block or rebate the wall, wave hello.', ['wave()']), ('The robots rebate seams, wave hello.', []), ('The big robots rebate seams, wave hello.', []), ('The robots quickly rebate seams, wave hello.', []), ('Do not just rebate the seam, wave hello.', ['wave()']), ('Do not now rebate the seam, wave hello.', ['wave()']), ('Grab the red block near the glass rebate bin.', ['walk_toward(target=red_block)', 'grab()'])])
def test_rebate_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
