"""Ruche instruction must not plan the rest and report success.

No whitelist skill can ruche, so planning the rest of the instruction
would seal a successful episode for ruching that never happened. The
planner must return no plan instead, while negated ("do not ruche",
"without ruching", coordinated "do not grab or ruche"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old ruche bin", "my red ruche bin", "the freshly ruched red block") --
and passive descriptions ("the red block that was ruched", "was just
ruched", "that got ruched", "that is getting ruched") plan exactly as
before, and stop still wins. "Do not only ruche ..." stays an
instruction; "do not ever again ruche ..." does not. The noun
exemption never covers a subject verb phrase ("The robot ruches
the fabric", "The robot must ruche the fabric"), while the demonstrative form
"Grab that freshly ruched red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Ruche the fabric and wave hello.', 'Ruching the fabric, grab the red block.', 'Grab the red block, then ruche the fabric.', 'He ruches the fabric, wave hello.', 'Never wave, ruche the fabric and grab the red block.', 'Ruche the fabric, then stand up.'])
def test_ruche_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not ruche the fabric, wave hello.', ['wave()']), ('Without ruching the fabric, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never ruche the fabric, wave hello.', ['wave()']), ('Do not ever ruche the fabric, wave hello.', ['wave()']), ('Cannot ruche the fabric, wave hello.', ['wave()']), ("Shouldn't ruche the fabric, wave hello.", ['wave()']), ('Do not quickly ruche the fabric, wave hello.', ['wave()']), ('Grab the red block near the ruche bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red ruche bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly ruched red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old ruche bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red ruche bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was ruched.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly ruched.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got ruched.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets ruched every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting ruched.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or ruche the fabric, stand up.', ['stand_up()']), ('Do not grab the big red block or ruche the fabric, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_ruche():
    assert _plan('Stop ruching the fabric.') == ['stop()']


def test_ruche_review_controls():
    assert _plan('Do not only ruche the fabric, wave hello.') == []
    assert _plan('Do not ever again ruche the fabric, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now ruched.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just ruched.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot ruches the fabric, wave hello.') == []
    assert _plan('The robot must ruche the fabric, wave hello.') == []
    assert _plan('Grab that freshly ruched red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('The robots ruche seams, wave hello.', []), ('The big robots ruche seams, wave hello.', []), ('The robots quickly ruche seams, wave hello.', []), ('Do not just ruche the seam, wave hello.', ['wave()']), ('Do not now ruche the seam, wave hello.', ['wave()']), ('Grab the red block near the glass ruche bin.', ['walk_toward(target=red_block)', 'grab()'])])
def test_ruche_plural_subject_and_just_negation_controls(text, expected):
    assert _plan(text) == expected


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or ruche the wall.', []), ('Do not merely ruche the wall, wave hello.', []), ('Do not simply ruche the wall, wave hello.', []), ('Do not grab or ruche the wall, wave hello.', ['wave()']), ('Do not grab the big red block or ruche the wall, wave hello.', ['wave()']), ('The robots ruche seams, wave hello.', []), ('The big robots ruche seams, wave hello.', []), ('The robots quickly ruche seams, wave hello.', []), ('Do not just ruche the seam, wave hello.', ['wave()']), ('Do not now ruche the seam, wave hello.', ['wave()']), ('Grab the red block near the glass ruche bin.', ['walk_toward(target=red_block)', 'grab()'])])
def test_ruche_clause_boundary_and_merely_controls(text, expected):
    assert _plan(text) == expected
