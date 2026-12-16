"""Phosphatize instruction must not plan the rest and report success.

No whitelist skill can phosphatize, so planning the rest of the instruction
would seal a successful episode for phosphatizing that never happened. The
planner must return no plan instead, while negated ("do not phosphatize",
"without phosphatizing", coordinated "do not grab or phosphatize"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old phosphatize bin", "my red phosphatize bin", "the freshly phosphatized red block") --
and passive descriptions ("the red block that was phosphatized", "was just
phosphatized", "that got phosphatized", "that is getting phosphatized") plan exactly as
before, and stop still wins. "Do not only phosphatize ..." stays an
instruction; "do not ever again phosphatize ..." does not. The noun
exemption never covers a subject verb phrase ("The robot phosphatizes
the steel", "The robot must phosphatize the steel"), while the demonstrative form
"Grab that freshly phosphatized red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Phosphatize the steel and wave hello.', 'Phosphatizing the steel, grab the red block.', 'Grab the red block, then phosphatize the steel.', 'He phosphatizes the steel, wave hello.', 'Never wave, phosphatize the steel and grab the red block.', 'Phosphatize the steel, then stand up.'])
def test_phosphatize_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not phosphatize the steel, wave hello.', ['wave()']), ('Without phosphatizing the steel, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never phosphatize the steel, wave hello.', ['wave()']), ('Do not ever phosphatize the steel, wave hello.', ['wave()']), ('Cannot phosphatize the steel, wave hello.', ['wave()']), ("Shouldn't phosphatize the steel, wave hello.", ['wave()']), ('Do not quickly phosphatize the steel, wave hello.', ['wave()']), ('Grab the red block near the phosphatize bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red phosphatize bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly phosphatized red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old phosphatize bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red phosphatize bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was phosphatized.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly phosphatized.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got phosphatized.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets phosphatized every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting phosphatized.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or phosphatize the steel, stand up.', ['stand_up()']), ('Do not grab the big red block or phosphatize the steel, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_phosphatize():
    assert _plan('Stop phosphatizing the steel.') == ['stop()']


def test_phosphatize_review_controls():
    assert _plan('Do not only phosphatize the steel, wave hello.') == []
    assert _plan('Do not ever again phosphatize the steel, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now phosphatized.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just phosphatized.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot phosphatizes the steel, wave hello.') == []
    assert _plan('The robot must phosphatize the steel, wave hello.') == []
    assert _plan('Grab that freshly phosphatized red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('The robots phosphatize seams, wave hello.', []), ('The big robots phosphatize seams, wave hello.', []), ('The robots quickly phosphatize seams, wave hello.', []), ('Do not just phosphatize the seam, wave hello.', ['wave()']), ('Do not now phosphatize the seam, wave hello.', ['wave()']), ('Grab the red block near the glass phosphatize bin.', ['walk_toward(target=red_block)', 'grab()'])])
def test_phosphatize_plural_subject_and_just_negation_controls(text, expected):
    assert _plan(text) == expected


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or phosphatize the wall.', []), ('Do not merely phosphatize the wall, wave hello.', []), ('Do not simply phosphatize the wall, wave hello.', []), ('Do not grab or phosphatize the wall, wave hello.', ['wave()']), ('Do not grab the big red block or phosphatize the wall, wave hello.', ['wave()']), ('The robots phosphatize seams, wave hello.', []), ('The big robots phosphatize seams, wave hello.', []), ('The robots quickly phosphatize seams, wave hello.', []), ('Do not just phosphatize the seam, wave hello.', ['wave()']), ('Do not now phosphatize the seam, wave hello.', ['wave()']), ('Grab the red block near the glass phosphatize bin.', ['walk_toward(target=red_block)', 'grab()'])])
def test_phosphatize_clause_boundary_and_merely_controls(text, expected):
    assert _plan(text) == expected
