"""Pasteurize instruction must not plan the rest and report success.

No whitelist skill can pasteurize, so planning the rest of the instruction
would seal a successful episode for pasteurizing that never happened. The
planner must return no plan instead, while negated ("do not pasteurize",
"without pasteurizing", coordinated "do not grab or pasteurize"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old pasteurize bin", "my red pasteurize bin", "the freshly pasteurized red block") --
and passive descriptions ("the red block that was pasteurized", "was just
pasteurized", "that got pasteurized", "that is getting pasteurized") plan exactly as
before, and stop still wins. "Do not only pasteurize ..." stays an
instruction; "do not ever again pasteurize ..." does not. The noun
exemption never covers a subject verb phrase ("The robot pasteurizes
the milk", "The robot must pasteurize the milk"), while the demonstrative form
"Grab that freshly pasteurized red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Pasteurize the milk and wave hello.', 'Pasteurizing the milk, grab the red block.', 'Grab the red block, then pasteurize the milk.', 'He pasteurizes the milk, wave hello.', 'Never wave, pasteurize the milk and grab the red block.', 'Pasteurize the milk, then stand up.'])
def test_pasteurize_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not pasteurize the milk, wave hello.', ['wave()']), ('Without pasteurizing the milk, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never pasteurize the milk, wave hello.', ['wave()']), ('Do not ever pasteurize the milk, wave hello.', ['wave()']), ('Cannot pasteurize the milk, wave hello.', ['wave()']), ("Shouldn't pasteurize the milk, wave hello.", ['wave()']), ('Do not quickly pasteurize the milk, wave hello.', ['wave()']), ('Grab the red block near the pasteurize bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red pasteurize bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly pasteurized red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old pasteurize bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red pasteurize bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was pasteurized.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly pasteurized.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got pasteurized.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets pasteurized every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting pasteurized.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or pasteurize the milk, stand up.', ['stand_up()']), ('Do not grab the big red block or pasteurize the milk, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_pasteurize():
    assert _plan('Stop pasteurizing the milk.') == ['stop()']


def test_pasteurize_review_controls():
    assert _plan('Do not only pasteurize the milk, wave hello.') == []
    assert _plan('Do not ever again pasteurize the milk, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now pasteurized.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just pasteurized.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot pasteurizes the milk, wave hello.') == []
    assert _plan('The robot must pasteurize the milk, wave hello.') == []
    assert _plan('Grab that freshly pasteurized red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('The robots pasteurize seams, wave hello.', []), ('The big robots pasteurize seams, wave hello.', []), ('The robots quickly pasteurize seams, wave hello.', []), ('Do not just pasteurize the seam, wave hello.', ['wave()']), ('Do not now pasteurize the seam, wave hello.', ['wave()']), ('Grab the red block near the glass pasteurize bin.', ['walk_toward(target=red_block)', 'grab()'])])
def test_pasteurize_plural_subject_and_just_negation_controls(text, expected):
    assert _plan(text) == expected


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or pasteurize the wall.', []), ('Do not merely pasteurize the wall, wave hello.', []), ('Do not simply pasteurize the wall, wave hello.', []), ('Do not grab or pasteurize the wall, wave hello.', ['wave()']), ('Do not grab the big red block or pasteurize the wall, wave hello.', ['wave()'])])
def test_pasteurize_clause_boundary_and_merely_controls(text, expected):
    assert _plan(text) == expected
