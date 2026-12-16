"""Foliate instruction must not plan the rest and report success.

No whitelist skill can foliate, so planning the rest of the instruction
would seal a successful episode for foliating that never happened. The
planner must return no plan instead, while negated ("do not foliate",
"without foliating", coordinated "do not grab or foliate"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old foliate bin", "my red foliate bin", "the freshly foliated red block") --
and passive descriptions ("the red block that was foliated", "was just
foliated", "that got foliated", "that is getting foliated") plan exactly as
before, and stop still wins. "Do not only foliate ..." stays an
instruction; "do not ever again foliate ..." does not. The noun
exemption never covers a subject verb phrase ("The robot foliates
the leaves", "The robot must foliate the leaves"), while the demonstrative form
"Grab that freshly foliated red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Foliate the leaves and wave hello.', 'Foliating the leaves, grab the red block.', 'Grab the red block, then foliate the leaves.', 'He foliates the leaves, wave hello.', 'Never wave, foliate the leaves and grab the red block.', 'Foliate the leaves, then stand up.'])
def test_foliate_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not foliate the leaves, wave hello.', ['wave()']), ('Without foliating the leaves, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never foliate the leaves, wave hello.', ['wave()']), ('Do not ever foliate the leaves, wave hello.', ['wave()']), ('Cannot foliate the leaves, wave hello.', ['wave()']), ("Shouldn't foliate the leaves, wave hello.", ['wave()']), ('Do not quickly foliate the leaves, wave hello.', ['wave()']), ('Grab the red block near the foliate bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red foliate bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly foliated red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old foliate bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red foliate bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was foliated.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly foliated.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got foliated.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets foliated every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting foliated.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or foliate the leaves, stand up.', ['stand_up()']), ('Do not grab the big red block or foliate the leaves, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_foliate():
    assert _plan('Stop foliating the leaves.') == ['stop()']


def test_foliate_review_controls():
    assert _plan('Do not only foliate the leaves, wave hello.') == []
    assert _plan('Do not ever again foliate the leaves, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now foliated.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just foliated.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot foliates the leaves, wave hello.') == []
    assert _plan('The robot must foliate the leaves, wave hello.') == []
    assert _plan('Grab that freshly foliated red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or foliate the wall.', []), ('Do not merely foliate the wall, wave hello.', []), ('Do not simply foliate the wall, wave hello.', []), ('Do not grab or foliate the wall, wave hello.', ['wave()']), ('Do not grab the big red block or foliate the wall, wave hello.', ['wave()']), ('The robots foliate seams, wave hello.', []), ('The big robots foliate seams, wave hello.', []), ('The robots quickly foliate seams, wave hello.', []), ('Do not just foliate the seam, wave hello.', ['wave()']), ('Do not now foliate the seam, wave hello.', ['wave()']), ('Grab the red block near the glass foliate bin.', ['walk_toward(target=red_block)', 'grab()'])])
def test_foliate_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
