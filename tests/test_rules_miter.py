"""Miter instruction must not plan the rest and report success.

No whitelist skill can miter, so planning the rest of the instruction
would seal a successful episode for mitering that never happened. The
planner must return no plan instead, while negated ("do not miter",
"without mitering", coordinated "do not grab or miter"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old miter bin", "my red miter bin", "the freshly mitered red block") --
and passive descriptions ("the red block that was mitered", "was just
mitered", "that got mitered", "that is getting mitered") plan exactly as
before, and stop still wins. "Do not only miter ..." stays an
instruction; "do not ever again miter ..." does not. The noun
exemption never covers a subject verb phrase ("The robot miters
the boards", "The robot must miter the boards"), while the demonstrative form
"Grab that freshly mitered red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Miter the boards and wave hello.', 'Mitering the boards, grab the red block.', 'Grab the red block, then miter the boards.', 'He miters the boards, wave hello.', 'Never wave, miter the boards and grab the red block.', 'Miter the boards, then stand up.'])
def test_miter_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not miter the boards, wave hello.', ['wave()']), ('Without mitering the boards, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never miter the boards, wave hello.', ['wave()']), ('Do not ever miter the boards, wave hello.', ['wave()']), ('Cannot miter the boards, wave hello.', ['wave()']), ("Shouldn't miter the boards, wave hello.", ['wave()']), ('Do not quickly miter the boards, wave hello.', ['wave()']), ('Grab the red block near the miter bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red miter bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly mitered red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old miter bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red miter bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was mitered.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly mitered.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got mitered.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets mitered every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting mitered.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or miter the boards, stand up.', ['stand_up()']), ('Do not grab the big red block or miter the boards, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_miter():
    assert _plan('Stop mitering the boards.') == ['stop()']


def test_miter_review_controls():
    assert _plan('Do not only miter the boards, wave hello.') == []
    assert _plan('Do not ever again miter the boards, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now mitered.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just mitered.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot miters the boards, wave hello.') == []
    assert _plan('The robot must miter the boards, wave hello.') == []
    assert _plan('Grab that freshly mitered red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or miter the wall.', []), ('Do not merely miter the wall, wave hello.', []), ('Do not simply miter the wall, wave hello.', []), ('Do not grab or miter the wall, wave hello.', ['wave()']), ('Do not grab the big red block or miter the wall, wave hello.', ['wave()']), ('The robots miter seams, wave hello.', []), ('The big robots miter seams, wave hello.', []), ('The robots quickly miter seams, wave hello.', []), ('Do not just miter the seam, wave hello.', ['wave()']), ('Do not now miter the seam, wave hello.', ['wave()']), ('Grab the red block near the glass miter bin.', ['walk_toward(target=red_block)', 'grab()'])])
def test_miter_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
