"""Topwork instruction must not plan the rest and report success.

No whitelist skill can topwork, so planning the rest of the instruction
would seal a successful episode for topworking that never happened. The
planner must return no plan instead, while negated ("do not topwork",
"without topworking", coordinated "do not grab or topwork"), noun/adjective
uses -- including modified and compound ones ("the red shiny new
topwork bin", "my red topwork bin", "the freshly topworked red block") --
and passive descriptions ("the red block that was topworked", "was just
topworked", "that got topworked", "that is getting topworked") plan exactly as
before, and stop still wins. "Do not only topwork ..." stays an
instruction; "do not ever again topwork ..." does not.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Topwork the tree and wave hello.', 'Topworking the tree, grab the red block.', 'Grab the red block, then topwork the tree.', 'He topworks the tree, wave hello.', 'Never wave, topwork the tree and grab the red block.', 'Topwork the tree, then stand up.'])
def test_topwork_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not topwork the tree, wave hello.', ['wave()']), ('Without topworking the tree, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never topwork the tree, wave hello.', ['wave()']), ('Do not ever topwork the tree, wave hello.', ['wave()']), ('Cannot topwork the tree, wave hello.', ['wave()']), ("Shouldn't topwork the tree, wave hello.", ['wave()']), ('Do not quickly topwork the tree, wave hello.', ['wave()']), ('Grab the red block near the topwork bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red topwork bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly topworked red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new topwork bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red topwork bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was topworked.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly topworked.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got topworked.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets topworked every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting topworked.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or topwork the tree, stand up.', ['stand_up()']), ('Do not grab the big red block or topwork the tree, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_topwork():
    assert _plan('Stop topworking the tree.') == ['stop()']


def test_topwork_review_controls():
    assert _plan('Do not only topwork the tree, wave hello.') == []
    assert _plan('Do not ever again topwork the tree, wave hello.') == ['wave()']
    assert _plan('Grab the red block near the red shiny new bright topwork bin.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that is now topworked.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just topworked.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that got topworked.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Never again topwork the tree, wave hello.') == ['wave()']


@pytest.mark.parametrize("text,expected", [('The robot topworks the panel, wave hello.', []), ('The robot must topwork the panel, wave hello.', []), ('My robot topworks the panel, wave hello.', []), ('Grab that freshly topworked red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not ever again topwork the panel, wave hello.', ['wave()']), ('Do not only topwork the panel, wave hello.', []), ('Grab the red block near the big shiny new red topwork bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was just topworked.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is now topworked.', ['walk_toward(target=red_block)', 'grab()'])])
def test_topwork_subject_and_demonstrative_controls(text, expected):
    assert _plan(text) == expected


@pytest.mark.parametrize("text,expected", [('The robots topwork seams, wave hello.', []), ('The big robots topwork seams, wave hello.', []), ('The robots quickly topwork seams, wave hello.', []), ('Do not just topwork the seam, wave hello.', ['wave()']), ('Do not now topwork the seam, wave hello.', ['wave()']), ('Grab the red block near the glass topwork bin.', ['walk_toward(target=red_block)', 'grab()'])])
def test_topwork_plural_subject_and_just_negation_controls(text, expected):
    assert _plan(text) == expected


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or topwork the wall.', []), ('Do not merely topwork the wall, wave hello.', []), ('Do not simply topwork the wall, wave hello.', []), ('Do not grab or topwork the wall, wave hello.', ['wave()']), ('Do not grab the big red block or topwork the wall, wave hello.', ['wave()']), ('The robots topwork seams, wave hello.', []), ('The big robots topwork seams, wave hello.', []), ('The robots quickly topwork seams, wave hello.', []), ('Do not just topwork the seam, wave hello.', ['wave()']), ('Do not now topwork the seam, wave hello.', ['wave()']), ('Grab the red block near the glass topwork bin.', ['walk_toward(target=red_block)', 'grab()'])])
def test_topwork_clause_boundary_and_merely_controls(text, expected):
    assert _plan(text) == expected
