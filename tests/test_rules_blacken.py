"""Blacken instruction must not plan the rest and report success.

No whitelist skill can blacken, so planning the rest of the instruction
would seal a successful episode for blackening that never happened. The
planner must return no plan instead, while negated ("do not blacken",
"without blackening", coordinated "do not grab or blacken"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old blacken bin", "my red blacken bin", "the freshly blackened red block") --
and passive descriptions ("the red block that was blackened", "was just
blackened", "that got blackened", "that is getting blackened") plan exactly as
before, and stop still wins. "Do not only blacken ..." stays an
instruction; "do not ever again blacken ..." does not. The noun
exemption never covers a subject verb phrase ("The robot blackens
the steel", "The robot must blacken the steel"), while the demonstrative form
"Grab that freshly blackened red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Blacken the steel and wave hello.', 'Blackening the steel, grab the red block.', 'Grab the red block, then blacken the steel.', 'He blackens the steel, wave hello.', 'Never wave, blacken the steel and grab the red block.', 'Blacken the steel, then stand up.'])
def test_blacken_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not blacken the steel, wave hello.', ['wave()']), ('Without blackening the steel, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never blacken the steel, wave hello.', ['wave()']), ('Do not ever blacken the steel, wave hello.', ['wave()']), ('Cannot blacken the steel, wave hello.', ['wave()']), ("Shouldn't blacken the steel, wave hello.", ['wave()']), ('Do not quickly blacken the steel, wave hello.', ['wave()']), ('Grab the red block near the blacken bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red blacken bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly blackened red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old blacken bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red blacken bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was blackened.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly blackened.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got blackened.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets blackened every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting blackened.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or blacken the steel, stand up.', ['stand_up()']), ('Do not grab the big red block or blacken the steel, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_blacken():
    assert _plan('Stop blackening the steel.') == ['stop()']


def test_blacken_review_controls():
    assert _plan('Do not only blacken the steel, wave hello.') == []
    assert _plan('Do not ever again blacken the steel, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now blackened.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just blackened.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot blackens the steel, wave hello.') == []
    assert _plan('The robot must blacken the steel, wave hello.') == []
    assert _plan('Grab that freshly blackened red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('The robots blacken seams, wave hello.', []), ('The big robots blacken seams, wave hello.', []), ('The robots quickly blacken seams, wave hello.', []), ('Do not just blacken the seam, wave hello.', ['wave()']), ('Do not now blacken the seam, wave hello.', ['wave()']), ('Grab the red block near the glass blacken bin.', ['walk_toward(target=red_block)', 'grab()'])])
def test_blacken_plural_subject_and_just_negation_controls(text, expected):
    assert _plan(text) == expected


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or blacken the wall.', []), ('Do not merely blacken the wall, wave hello.', []), ('Do not simply blacken the wall, wave hello.', []), ('Do not grab or blacken the wall, wave hello.', ['wave()']), ('Do not grab the big red block or blacken the wall, wave hello.', ['wave()']), ('The robots blacken seams, wave hello.', []), ('The big robots blacken seams, wave hello.', []), ('The robots quickly blacken seams, wave hello.', []), ('Do not just blacken the seam, wave hello.', ['wave()']), ('Do not now blacken the seam, wave hello.', ['wave()']), ('Grab the red block near the glass blacken bin.', ['walk_toward(target=red_block)', 'grab()'])])
def test_blacken_clause_boundary_and_merely_controls(text, expected):
    assert _plan(text) == expected
