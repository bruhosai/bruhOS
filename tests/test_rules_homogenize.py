"""Homogenize instruction must not plan the rest and report success.

No whitelist skill can homogenize, so planning the rest of the instruction
would seal a successful episode for homogenizing that never happened. The
planner must return no plan instead, while negated ("do not homogenize",
"without homogenizing", coordinated "do not grab or homogenize"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old homogenize bin", "my red homogenize bin", "the freshly homogenized red block") --
and passive descriptions ("the red block that was homogenized", "was just
homogenized", "that got homogenized", "that is getting homogenized") plan exactly as
before, and stop still wins. "Do not only homogenize ..." stays an
instruction; "do not ever again homogenize ..." does not. The noun
exemption never covers a subject verb phrase ("The robot homogenizes
the milk", "The robot must homogenize the milk"), while the demonstrative form
"Grab that freshly homogenized red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Homogenize the milk and wave hello.', 'Homogenizing the milk, grab the red block.', 'Grab the red block, then homogenize the milk.', 'He homogenizes the milk, wave hello.', 'Never wave, homogenize the milk and grab the red block.', 'Homogenize the milk, then stand up.'])
def test_homogenize_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not homogenize the milk, wave hello.', ['wave()']), ('Without homogenizing the milk, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never homogenize the milk, wave hello.', ['wave()']), ('Do not ever homogenize the milk, wave hello.', ['wave()']), ('Cannot homogenize the milk, wave hello.', ['wave()']), ("Shouldn't homogenize the milk, wave hello.", ['wave()']), ('Do not quickly homogenize the milk, wave hello.', ['wave()']), ('Grab the red block near the homogenize bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red homogenize bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly homogenized red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old homogenize bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red homogenize bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was homogenized.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly homogenized.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got homogenized.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets homogenized every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting homogenized.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or homogenize the milk, stand up.', ['stand_up()']), ('Do not grab the big red block or homogenize the milk, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_homogenize():
    assert _plan('Stop homogenizing the milk.') == ['stop()']


def test_homogenize_review_controls():
    assert _plan('Do not only homogenize the milk, wave hello.') == []
    assert _plan('Do not ever again homogenize the milk, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now homogenized.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just homogenized.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot homogenizes the milk, wave hello.') == []
    assert _plan('The robot must homogenize the milk, wave hello.') == []
    assert _plan('Grab that freshly homogenized red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('The robots homogenize seams, wave hello.', []), ('The big robots homogenize seams, wave hello.', []), ('The robots quickly homogenize seams, wave hello.', []), ('Do not just homogenize the seam, wave hello.', ['wave()']), ('Do not now homogenize the seam, wave hello.', ['wave()']), ('Grab the red block near the glass homogenize bin.', ['walk_toward(target=red_block)', 'grab()'])])
def test_homogenize_plural_subject_and_just_negation_controls(text, expected):
    assert _plan(text) == expected


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or homogenize the wall.', []), ('Do not merely homogenize the wall, wave hello.', []), ('Do not simply homogenize the wall, wave hello.', []), ('Do not grab or homogenize the wall, wave hello.', ['wave()']), ('Do not grab the big red block or homogenize the wall, wave hello.', ['wave()'])])
def test_homogenize_clause_boundary_and_merely_controls(text, expected):
    assert _plan(text) == expected
