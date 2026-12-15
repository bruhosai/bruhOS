"""Degorge instruction must not plan the rest and report success.

No whitelist skill can degorge, so planning the rest of the instruction
would seal a successful episode for degorging that never happened. The
planner must return no plan instead, while negated ("do not degorge",
"without degorging", coordinated "do not grab or degorge"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old degorge bin", "my red degorge bin", "the freshly degorged red block") --
and passive descriptions ("the red block that was degorged", "was just
degorged", "that got degorged", "that is getting degorged") plan exactly as
before, and stop still wins. "Do not only degorge ..." stays an
instruction; "do not ever again degorge ..." does not. The noun
exemption never covers a subject verb phrase ("The robot degorges
the bottle", "The robot must degorge the bottle"), while the demonstrative form
"Grab that freshly degorged red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Degorge the bottle and wave hello.', 'Degorging the bottle, grab the red block.', 'Grab the red block, then degorge the bottle.', 'He degorges the bottle, wave hello.', 'Never wave, degorge the bottle and grab the red block.', 'Degorge the bottle, then stand up.'])
def test_degorge_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not degorge the bottle, wave hello.', ['wave()']), ('Without degorging the bottle, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never degorge the bottle, wave hello.', ['wave()']), ('Do not ever degorge the bottle, wave hello.', ['wave()']), ('Cannot degorge the bottle, wave hello.', ['wave()']), ("Shouldn't degorge the bottle, wave hello.", ['wave()']), ('Do not quickly degorge the bottle, wave hello.', ['wave()']), ('Grab the red block near the degorge bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red degorge bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly degorged red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old degorge bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red degorge bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was degorged.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly degorged.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got degorged.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets degorged every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting degorged.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or degorge the bottle, stand up.', ['stand_up()']), ('Do not grab the big red block or degorge the bottle, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_degorge():
    assert _plan('Stop degorging the bottle.') == ['stop()']


def test_degorge_review_controls():
    assert _plan('Do not only degorge the bottle, wave hello.') == []
    assert _plan('Do not ever again degorge the bottle, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now degorged.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just degorged.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot degorges the bottle, wave hello.') == []
    assert _plan('The robot must degorge the bottle, wave hello.') == []
    assert _plan('Grab that freshly degorged red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or degorge the wall.', []), ('Do not merely degorge the wall, wave hello.', []), ('Do not simply degorge the wall, wave hello.', []), ('Do not solely degorge the wall, wave hello.', []), ('Do not grab or degorge the wall, wave hello.', ['wave()']), ('Do not grab the big red block or degorge the wall, wave hello.', ['wave()']), ('Grab the red block, neither wave nor degorge the wall.', ['walk_toward(target=red_block)', 'grab()']), ('Refrain from degorging the wall, wave hello.', ['wave()']), ('Avoid degorging the wall, wave hello.', ['wave()']), ('Skip degorging the wall, wave hello.', ['wave()']), ('The robots degorge seams, wave hello.', []), ('The big robots degorge seams, wave hello.', []), ('The robots quickly degorge seams, wave hello.', []), ('Do not just degorge the seam, wave hello.', ['wave()']), ('Do not now degorge the seam, wave hello.', ['wave()']), ('Grab the red block near the glass degorge bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children degorge hides, wave hello.', []), ('The robots do degorge hides, wave hello.', []), ('Do not grab the block, wave or degorge the wall, stand up.', [])])
def test_degorge_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or degorge the wall.', []), ('Do not merely degorge the wall, wave hello.', []), ('Do not simply degorge the wall, wave hello.', []), ('Do not solely degorge the wall, wave hello.', []), ('Do not grab or degorge the wall, wave hello.', ['wave()']), ('Do not grab the big red block or degorge the wall, wave hello.', ['wave()']), ('Grab the red block, neither wave nor degorge the wall.', ['walk_toward(target=red_block)', 'grab()']), ('Refrain from degorging the wall, wave hello.', ['wave()']), ('Avoid degorging the wall, wave hello.', ['wave()']), ('Skip degorging the wall, wave hello.', ['wave()']), ('The robots in the lab degorge seams, wave hello.', []), ('The robots that work degorge seams, wave hello.', []), ('The police degorge trays, wave hello.', []), ('The alumni degorge trays, wave hello.', []), ('Do not grab the big red block near the blue box or degorge the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly degorged.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently degorged.', ['walk_toward(target=red_block)', 'grab()']), ('Degorging is slow, wave hello.', ['wave()']), ('Degorge bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('The robots degorge seams, wave hello.', []), ('The big robots degorge seams, wave hello.', []), ('The robots quickly degorge seams, wave hello.', []), ('Do not just degorge the seam, wave hello.', ['wave()']), ('Do not now degorge the seam, wave hello.', ['wave()']), ('Grab the red block near the glass degorge bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children degorge hides, wave hello.', []), ('The robots do degorge hides, wave hello.', []), ('Do not grab the block, wave or degorge the wall, stand up.', []), ('The robots often degorge seams, wave hello.', []), ('The robots together degorge seams, wave hello.', [])])
def test_degorge_clause_boundary_and_merely_controls(text, expected):
    assert _plan(text) == expected
