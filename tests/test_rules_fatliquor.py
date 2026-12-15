"""Fatliquor instruction must not plan the rest and report success.

No whitelist skill can fatliquor, so planning the rest of the instruction
would seal a successful episode for fatliquoring that never happened. The
planner must return no plan instead, while negated ("do not fatliquor",
"without fatliquoring", coordinated "do not grab or fatliquor"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old fatliquor bin", "my red fatliquor bin", "the freshly fatliquored red block") --
and passive descriptions ("the red block that was fatliquored", "was just
fatliquored", "that got fatliquored", "that is getting fatliquored") plan exactly as
before, and stop still wins. "Do not only fatliquor ..." stays an
instruction; "do not ever again fatliquor ..." does not. The noun
exemption never covers a subject verb phrase ("The robot fatliquors
the hide", "The robot must fatliquor the hide"), while the demonstrative form
"Grab that freshly fatliquored red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Fatliquor the hide and wave hello.', 'Fatliquoring the hide, grab the red block.', 'Grab the red block, then fatliquor the hide.', 'He fatliquors the hide, wave hello.', 'Never wave, fatliquor the hide and grab the red block.', 'Fatliquor the hide, then stand up.'])
def test_fatliquor_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not fatliquor the hide, wave hello.', ['wave()']), ('Without fatliquoring the hide, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never fatliquor the hide, wave hello.', ['wave()']), ('Do not ever fatliquor the hide, wave hello.', ['wave()']), ('Cannot fatliquor the hide, wave hello.', ['wave()']), ("Shouldn't fatliquor the hide, wave hello.", ['wave()']), ('Do not quickly fatliquor the hide, wave hello.', ['wave()']), ('Grab the red block near the fatliquor bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red fatliquor bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly fatliquored red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old fatliquor bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red fatliquor bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was fatliquored.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly fatliquored.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got fatliquored.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets fatliquored every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting fatliquored.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or fatliquor the hide, stand up.', ['stand_up()']), ('Do not grab the big red block or fatliquor the hide, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_fatliquor():
    assert _plan('Stop fatliquoring the hide.') == ['stop()']


def test_fatliquor_review_controls():
    assert _plan('Do not only fatliquor the hide, wave hello.') == []
    assert _plan('Do not ever again fatliquor the hide, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now fatliquored.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just fatliquored.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot fatliquors the hide, wave hello.') == []
    assert _plan('The robot must fatliquor the hide, wave hello.') == []
    assert _plan('Grab that freshly fatliquored red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or fatliquor the wall.', []), ('Do not merely fatliquor the wall, wave hello.', []), ('Do not simply fatliquor the wall, wave hello.', []), ('Do not grab or fatliquor the wall, wave hello.', ['wave()']), ('Do not grab the big red block or fatliquor the wall, wave hello.', ['wave()']), ('The robots fatliquor seams, wave hello.', []), ('The big robots fatliquor seams, wave hello.', []), ('The robots quickly fatliquor seams, wave hello.', []), ('Do not just fatliquor the seam, wave hello.', ['wave()']), ('Do not now fatliquor the seam, wave hello.', ['wave()']), ('Grab the red block near the glass fatliquor bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children fatliquor hides, wave hello.', []), ('The robots do fatliquor hides, wave hello.', []), ('Do not grab the block, wave or fatliquor the wall, stand up.', [])])
def test_fatliquor_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
