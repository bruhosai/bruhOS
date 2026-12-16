"""Passivate instruction must not plan the rest and report success.

No whitelist skill can passivate, so planning the rest of the instruction
would seal a successful episode for passivating that never happened. The
planner must return no plan instead, while negated ("do not passivate",
"without passivating", coordinated "do not grab or passivate"), noun/adjective
uses -- including modified and compound ones ("the red shiny new
passivate bin", "my red passivate bin", "the freshly passivated red block") --
and passive descriptions ("the red block that was passivated", "was just
passivated", "that got passivated", "that is getting passivated") plan exactly as
before, and stop still wins. "Do not only passivate ..." stays an
instruction; "do not ever again passivate ..." does not.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Passivate the steel and wave hello.', 'Passivating the steel, grab the red block.', 'Grab the red block, then passivate the steel.', 'He passivates the steel, wave hello.', 'Never wave, passivate the steel and grab the red block.', 'Passivate the steel, then stand up.'])
def test_passivate_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not passivate the steel, wave hello.', ['wave()']), ('Without passivating the steel, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never passivate the steel, wave hello.', ['wave()']), ('Do not ever passivate the steel, wave hello.', ['wave()']), ('Cannot passivate the steel, wave hello.', ['wave()']), ("Shouldn't passivate the steel, wave hello.", ['wave()']), ('Do not quickly passivate the steel, wave hello.', ['wave()']), ('Grab the red block near the passivate bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red passivate bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly passivated red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new passivate bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red passivate bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was passivated.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly passivated.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got passivated.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets passivated every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting passivated.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or passivate the steel, stand up.', ['stand_up()']), ('Do not grab the big red block or passivate the steel, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_passivate():
    assert _plan('Stop passivating the steel.') == ['stop()']


def test_passivate_review_controls():
    assert _plan('Do not only passivate the steel, wave hello.') == []
    assert _plan('Do not ever again passivate the steel, wave hello.') == ['wave()']
    assert _plan('Grab the red block near the red shiny new bright passivate bin.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that is now passivated.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just passivated.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that got passivated.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Never again passivate the steel, wave hello.') == ['wave()']


@pytest.mark.parametrize("text,expected", [('The robot passivates the panel, wave hello.', []), ('The robot must passivate the panel, wave hello.', []), ('My robot passivates the panel, wave hello.', []), ('Grab that freshly passivated red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not ever again passivate the panel, wave hello.', ['wave()']), ('Do not only passivate the panel, wave hello.', []), ('Grab the red block near the big shiny new red passivate bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was just passivated.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is now passivated.', ['walk_toward(target=red_block)', 'grab()'])])
def test_passivate_subject_and_demonstrative_controls(text, expected):
    assert _plan(text) == expected


@pytest.mark.parametrize("text,expected", [('The robots passivate seams, wave hello.', []), ('The big robots passivate seams, wave hello.', []), ('The robots quickly passivate seams, wave hello.', []), ('Do not just passivate the seam, wave hello.', ['wave()']), ('Do not now passivate the seam, wave hello.', ['wave()']), ('Grab the red block near the glass passivate bin.', ['walk_toward(target=red_block)', 'grab()'])])
def test_passivate_plural_subject_and_just_negation_controls(text, expected):
    assert _plan(text) == expected


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or passivate the wall.', []), ('Do not merely passivate the wall, wave hello.', []), ('Do not simply passivate the wall, wave hello.', []), ('Do not grab or passivate the wall, wave hello.', ['wave()']), ('Do not grab the big red block or passivate the wall, wave hello.', ['wave()']), ('The robots passivate seams, wave hello.', []), ('The big robots passivate seams, wave hello.', []), ('The robots quickly passivate seams, wave hello.', []), ('Do not just passivate the seam, wave hello.', ['wave()']), ('Do not now passivate the seam, wave hello.', ['wave()']), ('Grab the red block near the glass passivate bin.', ['walk_toward(target=red_block)', 'grab()'])])
def test_passivate_clause_boundary_and_merely_controls(text, expected):
    assert _plan(text) == expected
