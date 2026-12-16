"""Defoliate instruction must not plan the rest and report success.

No whitelist skill can defoliate, so planning the rest of the instruction
would seal a successful episode for defoliating that never happened. The
planner must return no plan instead, while negated ("do not defoliate",
"without defoliating", coordinated "do not grab or defoliate"), noun/adjective
uses -- including modified and compound ones ("the red shiny new
defoliate bin", "my red defoliate bin", "the freshly defoliated red block") --
and passive descriptions ("the red block that was defoliated", "was just
defoliated", "that got defoliated", "that is getting defoliated") plan exactly as
before, and stop still wins. "Do not only defoliate ..." stays an
instruction; "do not ever again defoliate ..." does not.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Defoliate the plant and wave hello.', 'Defoliating the plant, grab the red block.', 'Grab the red block, then defoliate the plant.', 'He defoliates the plant, wave hello.', 'Never wave, defoliate the plant and grab the red block.', 'Defoliate the plant, then stand up.'])
def test_defoliate_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not defoliate the plant, wave hello.', ['wave()']), ('Without defoliating the plant, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never defoliate the plant, wave hello.', ['wave()']), ('Do not ever defoliate the plant, wave hello.', ['wave()']), ('Cannot defoliate the plant, wave hello.', ['wave()']), ("Shouldn't defoliate the plant, wave hello.", ['wave()']), ('Do not quickly defoliate the plant, wave hello.', ['wave()']), ('Grab the red block near the defoliate bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red defoliate bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly defoliated red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new defoliate bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red defoliate bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was defoliated.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly defoliated.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got defoliated.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets defoliated every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting defoliated.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or defoliate the plant, stand up.', ['stand_up()']), ('Do not grab the big red block or defoliate the plant, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_defoliate():
    assert _plan('Stop defoliating the plant.') == ['stop()']


def test_defoliate_review_controls():
    assert _plan('Do not only defoliate the plant, wave hello.') == []
    assert _plan('Do not ever again defoliate the plant, wave hello.') == ['wave()']
    assert _plan('Grab the red block near the red shiny new bright defoliate bin.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that is now defoliated.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just defoliated.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that got defoliated.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Never again defoliate the plant, wave hello.') == ['wave()']


@pytest.mark.parametrize("text,expected", [('The robot defoliates the plant, wave hello.', []), ('The robot must defoliate the plant, wave hello.', []), ('My robot defoliates the plant, wave hello.', []), ('Grab that freshly defoliated red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not ever again defoliate the plant, wave hello.', ['wave()']), ('Do not only defoliate the plant, wave hello.', []), ('Grab the red block near the big shiny new red defoliate bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was just defoliated.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is now defoliated.', ['walk_toward(target=red_block)', 'grab()'])])
def test_defoliate_subject_and_demonstrative_controls(text, expected):
    assert _plan(text) == expected


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or defoliate the wall.', []), ('Do not merely defoliate the wall, wave hello.', []), ('Do not simply defoliate the wall, wave hello.', []), ('Do not grab or defoliate the wall, wave hello.', ['wave()']), ('Do not grab the big red block or defoliate the wall, wave hello.', ['wave()']), ('The robots defoliate seams, wave hello.', []), ('The big robots defoliate seams, wave hello.', []), ('The robots quickly defoliate seams, wave hello.', []), ('Do not just defoliate the seam, wave hello.', ['wave()']), ('Do not now defoliate the seam, wave hello.', ['wave()']), ('Grab the red block near the glass defoliate bin.', ['walk_toward(target=red_block)', 'grab()'])])
def test_defoliate_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
