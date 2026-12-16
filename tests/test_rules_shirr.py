"""Shirr instruction must not plan the rest and report success.

No whitelist skill can shirr, so planning the rest of the instruction
would seal a successful episode for shirring that never happened. The
planner must return no plan instead, while negated ("do not shirr",
"without shirring", coordinated "do not grab or shirr"), noun/adjective
uses -- including modified and compound ones ("the red shiny new
shirr bin", "my red shirr bin", "the freshly shirred red block") --
and passive descriptions ("the red block that was shirred", "was just
shirred", "that got shirred", "that is getting shirred") plan exactly as
before, and stop still wins. "Do not only shirr ..." stays an
instruction; "do not ever again shirr ..." does not.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Shirr the fabric and wave hello.', 'Shirring the fabric, grab the red block.', 'Grab the red block, then shirr the fabric.', 'He shirrs the fabric, wave hello.', 'Never wave, shirr the fabric and grab the red block.', 'Shirr the fabric, then stand up.'])
def test_shirr_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not shirr the fabric, wave hello.', ['wave()']), ('Without shirring the fabric, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never shirr the fabric, wave hello.', ['wave()']), ('Do not ever shirr the fabric, wave hello.', ['wave()']), ('Cannot shirr the fabric, wave hello.', ['wave()']), ("Shouldn't shirr the fabric, wave hello.", ['wave()']), ('Do not quickly shirr the fabric, wave hello.', ['wave()']), ('Grab the red block near the shirr bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shirr bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly shirred red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new shirr bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red shirr bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was shirred.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly shirred.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got shirred.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets shirred every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting shirred.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or shirr the fabric, stand up.', ['stand_up()']), ('Do not grab the big red block or shirr the fabric, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_shirr():
    assert _plan('Stop shirring the fabric.') == ['stop()']


def test_shirr_review_controls():
    assert _plan('Do not only shirr the fabric, wave hello.') == []
    assert _plan('Do not ever again shirr the fabric, wave hello.') == ['wave()']
    assert _plan('Grab the red block near the red shiny new bright shirr bin.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that is now shirred.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just shirred.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that got shirred.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Never again shirr the fabric, wave hello.') == ['wave()']


@pytest.mark.parametrize("text,expected", [('The robot shirrs the panel, wave hello.', []), ('The robot must shirr the panel, wave hello.', []), ('My robot shirrs the panel, wave hello.', []), ('Grab that freshly shirred red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not ever again shirr the panel, wave hello.', ['wave()']), ('Do not only shirr the panel, wave hello.', []), ('Grab the red block near the big shiny new red shirr bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was just shirred.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is now shirred.', ['walk_toward(target=red_block)', 'grab()'])])
def test_shirr_subject_and_demonstrative_controls(text, expected):
    assert _plan(text) == expected


@pytest.mark.parametrize("text,expected", [('The robots shirr seams, wave hello.', []), ('The big robots shirr seams, wave hello.', []), ('The robots quickly shirr seams, wave hello.', []), ('Do not just shirr the seam, wave hello.', ['wave()']), ('Do not now shirr the seam, wave hello.', ['wave()']), ('Grab the red block near the glass shirr bin.', ['walk_toward(target=red_block)', 'grab()'])])
def test_shirr_plural_subject_and_just_negation_controls(text, expected):
    assert _plan(text) == expected


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or shirr the wall.', []), ('Do not merely shirr the wall, wave hello.', []), ('Do not simply shirr the wall, wave hello.', []), ('Do not grab or shirr the wall, wave hello.', ['wave()']), ('Do not grab the big red block or shirr the wall, wave hello.', ['wave()']), ('The robots shirr seams, wave hello.', []), ('The big robots shirr seams, wave hello.', []), ('The robots quickly shirr seams, wave hello.', []), ('Do not just shirr the seam, wave hello.', ['wave()']), ('Do not now shirr the seam, wave hello.', ['wave()']), ('Grab the red block near the glass shirr bin.', ['walk_toward(target=red_block)', 'grab()'])])
def test_shirr_clause_boundary_and_merely_controls(text, expected):
    assert _plan(text) == expected
