"""Heckle instruction must not plan the rest and report success.

No whitelist skill can heckle, so planning the rest of the instruction
would seal a successful episode for heckling that never happened. The
planner must return no plan instead, while negated ("do not heckle",
"without heckling", coordinated "do not grab or heckle"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old heckle bin", "my red heckle bin", "the freshly heckled red block") --
and passive descriptions ("the red block that was heckled", "was just
heckled", "that got heckled", "that is getting heckled") plan exactly as
before, and stop still wins. "Do not only heckle ..." stays an
instruction; "do not ever again heckle ..." does not. The noun
exemption never covers a subject verb phrase ("The robot heckles
the flax", "The robot must heckle the flax"), while the demonstrative form
"Grab that freshly heckled red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Heckle the flax and wave hello.', 'Heckling the flax, grab the red block.', 'Grab the red block, then heckle the flax.', 'He heckles the flax, wave hello.', 'Never wave, heckle the flax and grab the red block.', 'Heckle the flax, then stand up.'])
def test_heckle_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not heckle the flax, wave hello.', ['wave()']), ('Without heckling the flax, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never heckle the flax, wave hello.', ['wave()']), ('Do not ever heckle the flax, wave hello.', ['wave()']), ('Cannot heckle the flax, wave hello.', ['wave()']), ("Shouldn't heckle the flax, wave hello.", ['wave()']), ('Do not quickly heckle the flax, wave hello.', ['wave()']), ('Grab the red block near the heckle bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red heckle bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly heckled red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old heckle bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red heckle bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was heckled.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly heckled.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got heckled.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets heckled every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting heckled.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or heckle the flax, stand up.', ['stand_up()']), ('Do not grab the big red block or heckle the flax, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_heckle():
    assert _plan('Stop heckling the flax.') == ['stop()']


def test_heckle_review_controls():
    assert _plan('Do not only heckle the flax, wave hello.') == []
    assert _plan('Do not ever again heckle the flax, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now heckled.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just heckled.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot heckles the flax, wave hello.') == []
    assert _plan('The robot must heckle the flax, wave hello.') == []
    assert _plan('Grab that freshly heckled red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or heckle the wall.', []), ('Do not merely heckle the wall, wave hello.', []), ('Do not simply heckle the wall, wave hello.', []), ('Do not solely heckle the wall, wave hello.', []), ('Do not grab or heckle the wall, wave hello.', ['wave()']), ('Do not grab the big red block or heckle the wall, wave hello.', ['wave()']), ('The robots heckle seams, wave hello.', []), ('The big robots heckle seams, wave hello.', []), ('The robots quickly heckle seams, wave hello.', []), ('Do not just heckle the seam, wave hello.', ['wave()']), ('Do not now heckle the seam, wave hello.', ['wave()']), ('Grab the red block near the glass heckle bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children heckle hides, wave hello.', []), ('The robots do heckle hides, wave hello.', []), ('Do not grab the block, wave or heckle the wall, stand up.', [])])
def test_heckle_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
