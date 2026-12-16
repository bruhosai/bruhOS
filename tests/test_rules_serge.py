"""Serge instruction must not plan the rest and report success.

No whitelist skill can serge, so planning the rest of the instruction
would seal a successful episode for serging that never happened. The
planner must return no plan instead, while negated ("do not serge",
"without serging", coordinated "do not grab or serge"), noun/adjective
uses -- including modified and compound ones ("the red shiny new
serge bin", "my red serge bin", "the freshly serged red block") --
and passive descriptions ("the red block that was serged", "was just
serged", "that got serged", "that is getting serged") plan exactly as
before, and stop still wins. "Do not only serge ..." stays an
instruction; "do not ever again serge ..." does not.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Serge the seam and wave hello.', 'Serging the seam, grab the red block.', 'Grab the red block, then serge the seam.', 'He serges the seam, wave hello.', 'Never wave, serge the seam and grab the red block.', 'Serge the seam, then stand up.'])
def test_serge_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not serge the seam, wave hello.', ['wave()']), ('Without serging the seam, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never serge the seam, wave hello.', ['wave()']), ('Do not ever serge the seam, wave hello.', ['wave()']), ('Cannot serge the seam, wave hello.', ['wave()']), ("Shouldn't serge the seam, wave hello.", ['wave()']), ('Do not quickly serge the seam, wave hello.', ['wave()']), ('Grab the red block near the serge bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red serge bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly serged red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new serge bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red serge bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was serged.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly serged.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got serged.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets serged every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting serged.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or serge the seam, stand up.', ['stand_up()']), ('Do not grab the big red block or serge the seam, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_serge():
    assert _plan('Stop serging the seam.') == ['stop()']


def test_serge_review_controls():
    assert _plan('Do not only serge the seam, wave hello.') == []
    assert _plan('Do not ever again serge the seam, wave hello.') == ['wave()']
    assert _plan('Grab the red block near the red shiny new bright serge bin.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that is now serged.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just serged.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that got serged.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Never again serge the seam, wave hello.') == ['wave()']


@pytest.mark.parametrize("text,expected", [('The robot serges the panel, wave hello.', []), ('The robot must serge the panel, wave hello.', []), ('My robot serges the panel, wave hello.', []), ('Grab that freshly serged red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not ever again serge the panel, wave hello.', ['wave()']), ('Do not only serge the panel, wave hello.', []), ('Grab the red block near the big shiny new red serge bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was just serged.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is now serged.', ['walk_toward(target=red_block)', 'grab()'])])
def test_serge_subject_and_demonstrative_controls(text, expected):
    assert _plan(text) == expected


@pytest.mark.parametrize("text,expected", [('The robots serge seams, wave hello.', []), ('The big robots serge seams, wave hello.', []), ('The robots quickly serge seams, wave hello.', []), ('Do not just serge the seam, wave hello.', ['wave()']), ('Do not now serge the seam, wave hello.', ['wave()']), ('Grab the red block near the glass serge bin.', ['walk_toward(target=red_block)', 'grab()'])])
def test_serge_plural_subject_and_just_negation_controls(text, expected):
    assert _plan(text) == expected


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or serge the wall.', []), ('Do not merely serge the wall, wave hello.', []), ('Do not simply serge the wall, wave hello.', []), ('Do not grab or serge the wall, wave hello.', ['wave()']), ('Do not grab the big red block or serge the wall, wave hello.', ['wave()']), ('The robots serge seams, wave hello.', []), ('The big robots serge seams, wave hello.', []), ('The robots quickly serge seams, wave hello.', []), ('Do not just serge the seam, wave hello.', ['wave()']), ('Do not now serge the seam, wave hello.', ['wave()']), ('Grab the red block near the glass serge bin.', ['walk_toward(target=red_block)', 'grab()'])])
def test_serge_clause_boundary_and_merely_controls(text, expected):
    assert _plan(text) == expected
