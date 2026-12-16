"""Deodorize instruction must not plan the rest and report success.

No whitelist skill can deodorize, so planning the rest of the instruction
would seal a successful episode for deodorizing that never happened. The
planner must return no plan instead, while negated ("do not deodorize",
"without deodorizing", coordinated "do not grab or deodorize"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old deodorize bin", "my red deodorize bin", "the freshly deodorized red block") --
and passive descriptions ("the red block that was deodorized", "was just
deodorized", "that got deodorized", "that is getting deodorized") plan exactly as
before, and stop still wins. "Do not only deodorize ..." stays an
instruction; "do not ever again deodorize ..." does not. The noun
exemption never covers a subject verb phrase ("The robot deodorizes
the room", "The robot must deodorize the room"), while the demonstrative form
"Grab that freshly deodorized red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Deodorize the room and wave hello.', 'Deodorizing the room, grab the red block.', 'Grab the red block, then deodorize the room.', 'He deodorizes the room, wave hello.', 'Never wave, deodorize the room and grab the red block.', 'Deodorize the room, then stand up.'])
def test_deodorize_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not deodorize the room, wave hello.', ['wave()']), ('Without deodorizing the room, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never deodorize the room, wave hello.', ['wave()']), ('Do not ever deodorize the room, wave hello.', ['wave()']), ('Cannot deodorize the room, wave hello.', ['wave()']), ("Shouldn't deodorize the room, wave hello.", ['wave()']), ('Do not quickly deodorize the room, wave hello.', ['wave()']), ('Grab the red block near the deodorize bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red deodorize bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly deodorized red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old deodorize bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red deodorize bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was deodorized.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly deodorized.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got deodorized.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets deodorized every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting deodorized.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or deodorize the room, stand up.', ['stand_up()']), ('Do not grab the big red block or deodorize the room, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_deodorize():
    assert _plan('Stop deodorizing the room.') == ['stop()']


def test_deodorize_review_controls():
    assert _plan('Do not only deodorize the room, wave hello.') == []
    assert _plan('Do not ever again deodorize the room, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now deodorized.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just deodorized.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot deodorizes the room, wave hello.') == []
    assert _plan('The robot must deodorize the room, wave hello.') == []
    assert _plan('Grab that freshly deodorized red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('The robots deodorize seams, wave hello.', []), ('The big robots deodorize seams, wave hello.', []), ('The robots quickly deodorize seams, wave hello.', []), ('Do not just deodorize the seam, wave hello.', ['wave()']), ('Do not now deodorize the seam, wave hello.', ['wave()']), ('Grab the red block near the glass deodorize bin.', ['walk_toward(target=red_block)', 'grab()'])])
def test_deodorize_plural_subject_and_just_negation_controls(text, expected):
    assert _plan(text) == expected


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or deodorize the wall.', []), ('Do not merely deodorize the wall, wave hello.', []), ('Do not simply deodorize the wall, wave hello.', []), ('Do not grab or deodorize the wall, wave hello.', ['wave()']), ('Do not grab the big red block or deodorize the wall, wave hello.', ['wave()'])])
def test_deodorize_clause_boundary_and_merely_controls(text, expected):
    assert _plan(text) == expected
