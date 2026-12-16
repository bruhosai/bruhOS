"""Incubate instruction must not plan the rest and report success.

No whitelist skill can incubate, so planning the rest of the instruction
would seal a successful episode for incubating that never happened. The
planner must return no plan instead, while negated ("do not incubate",
"without incubating", coordinated "do not grab or incubate"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old incubate bin", "my red incubate bin", "the freshly incubated red block") --
and passive descriptions ("the red block that was incubated", "was just
incubated", "that got incubated", "that is getting incubated") plan exactly as
before, and stop still wins. "Do not only incubate ..." stays an
instruction; "do not ever again incubate ..." does not. The noun
exemption never covers a subject verb phrase ("The robot incubates
the eggs", "The robot must incubate the eggs"), while the demonstrative form
"Grab that freshly incubated red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Incubate the eggs and wave hello.', 'Incubating the eggs, grab the red block.', 'Grab the red block, then incubate the eggs.', 'He incubates the eggs, wave hello.', 'Never wave, incubate the eggs and grab the red block.', 'Incubate the eggs, then stand up.'])
def test_incubate_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not incubate the eggs, wave hello.', ['wave()']), ('Without incubating the eggs, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never incubate the eggs, wave hello.', ['wave()']), ('Do not ever incubate the eggs, wave hello.', ['wave()']), ('Cannot incubate the eggs, wave hello.', ['wave()']), ("Shouldn't incubate the eggs, wave hello.", ['wave()']), ('Do not quickly incubate the eggs, wave hello.', ['wave()']), ('Grab the red block near the incubate bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red incubate bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly incubated red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old incubate bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red incubate bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was incubated.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly incubated.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got incubated.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets incubated every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting incubated.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or incubate the eggs, stand up.', ['stand_up()']), ('Do not grab the big red block or incubate the eggs, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_incubate():
    assert _plan('Stop incubating the eggs.') == ['stop()']


def test_incubate_review_controls():
    assert _plan('Do not only incubate the eggs, wave hello.') == []
    assert _plan('Do not ever again incubate the eggs, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now incubated.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just incubated.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot incubates the eggs, wave hello.') == []
    assert _plan('The robot must incubate the eggs, wave hello.') == []
    assert _plan('Grab that freshly incubated red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or incubate the wall.', []), ('Do not merely incubate the wall, wave hello.', []), ('Do not simply incubate the wall, wave hello.', []), ('Do not grab or incubate the wall, wave hello.', ['wave()']), ('Do not grab the big red block or incubate the wall, wave hello.', ['wave()']), ('The robots incubate seams, wave hello.', []), ('The big robots incubate seams, wave hello.', []), ('The robots quickly incubate seams, wave hello.', []), ('Do not just incubate the seam, wave hello.', ['wave()']), ('Do not now incubate the seam, wave hello.', ['wave()']), ('Grab the red block near the glass incubate bin.', ['walk_toward(target=red_block)', 'grab()'])])
def test_incubate_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
