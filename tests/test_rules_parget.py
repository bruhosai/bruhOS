"""Parget instruction must not plan the rest and report success.

No whitelist skill can parget, so planning the rest of the instruction
would seal a successful episode for pargeting that never happened. The
planner must return no plan instead, while negated ("do not parget",
"without pargeting", coordinated "do not grab or parget"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old parget bin", "my red parget bin", "the freshly pargeted red block") --
and passive descriptions ("the red block that was pargeted", "was just
pargeted", "that got pargeted", "that is getting pargeted") plan exactly as
before, and stop still wins. "Do not only parget ..." stays an
instruction; "do not ever again parget ..." does not. The noun
exemption never covers a subject verb phrase ("The robot pargets
the wall", "The robot must parget the wall"), while the demonstrative form
"Grab that freshly pargeted red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Parget the wall and wave hello.', 'Pargeting the wall, grab the red block.', 'Grab the red block, then parget the wall.', 'He pargets the wall, wave hello.', 'Never wave, parget the wall and grab the red block.', 'Parget the wall, then stand up.'])
def test_parget_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not parget the wall, wave hello.', ['wave()']), ('Without pargeting the wall, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never parget the wall, wave hello.', ['wave()']), ('Do not ever parget the wall, wave hello.', ['wave()']), ('Cannot parget the wall, wave hello.', ['wave()']), ("Shouldn't parget the wall, wave hello.", ['wave()']), ('Do not quickly parget the wall, wave hello.', ['wave()']), ('Grab the red block near the parget bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red parget bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly pargeted red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old parget bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red parget bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was pargeted.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly pargeted.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got pargeted.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets pargeted every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting pargeted.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or parget the wall, stand up.', ['stand_up()']), ('Do not grab the big red block or parget the wall, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_parget():
    assert _plan('Stop pargeting the wall.') == ['stop()']


def test_parget_review_controls():
    assert _plan('Do not only parget the wall, wave hello.') == []
    assert _plan('Do not ever again parget the wall, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now pargeted.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just pargeted.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot pargets the wall, wave hello.') == []
    assert _plan('The robot must parget the wall, wave hello.') == []
    assert _plan('Grab that freshly pargeted red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or parget the wall.', []), ('Do not merely parget the wall, wave hello.', []), ('Do not simply parget the wall, wave hello.', []), ('Do not grab or parget the wall, wave hello.', ['wave()']), ('Do not grab the big red block or parget the wall, wave hello.', ['wave()']), ('The robots parget seams, wave hello.', []), ('The big robots parget seams, wave hello.', []), ('The robots quickly parget seams, wave hello.', []), ('Do not just parget the seam, wave hello.', ['wave()']), ('Do not now parget the seam, wave hello.', ['wave()']), ('Grab the red block near the glass parget bin.', ['walk_toward(target=red_block)', 'grab()'])])
def test_parget_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
