"""Decarburize instruction must not plan the rest and report success.

No whitelist skill can decarburize, so planning the rest of the instruction
would seal a successful episode for decarburizing that never happened. The
planner must return no plan instead, while negated ("do not decarburize",
"without decarburizing", coordinated "do not grab or decarburize"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old decarburize bin", "my red decarburize bin", "the freshly decarburized red block") --
and passive descriptions ("the red block that was decarburized", "was just
decarburized", "that got decarburized", "that is getting decarburized") plan exactly as
before, and stop still wins. "Do not only decarburize ..." stays an
instruction; "do not ever again decarburize ..." does not. The noun
exemption never covers a subject verb phrase ("The robot decarburizes
the steel", "The robot must decarburize the steel"), while the demonstrative form
"Grab that freshly decarburized red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Decarburize the steel and wave hello.', 'Decarburizing the steel, grab the red block.', 'Grab the red block, then decarburize the steel.', 'He decarburizes the steel, wave hello.', 'Never wave, decarburize the steel and grab the red block.', 'Decarburize the steel, then stand up.'])
def test_decarburize_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not decarburize the steel, wave hello.', ['wave()']), ('Without decarburizing the steel, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never decarburize the steel, wave hello.', ['wave()']), ('Do not ever decarburize the steel, wave hello.', ['wave()']), ('Cannot decarburize the steel, wave hello.', ['wave()']), ("Shouldn't decarburize the steel, wave hello.", ['wave()']), ('Do not quickly decarburize the steel, wave hello.', ['wave()']), ('Grab the red block near the decarburize bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red decarburize bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly decarburized red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old decarburize bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red decarburize bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was decarburized.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly decarburized.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got decarburized.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets decarburized every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting decarburized.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or decarburize the steel, stand up.', ['stand_up()']), ('Do not grab the big red block or decarburize the steel, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_decarburize():
    assert _plan('Stop decarburizing the steel.') == ['stop()']


def test_decarburize_review_controls():
    assert _plan('Do not only decarburize the steel, wave hello.') == []
    assert _plan('Do not ever again decarburize the steel, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now decarburized.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just decarburized.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot decarburizes the steel, wave hello.') == []
    assert _plan('The robot must decarburize the steel, wave hello.') == []
    assert _plan('Grab that freshly decarburized red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or decarburize the wall.', []), ('Do not merely decarburize the wall, wave hello.', []), ('Do not simply decarburize the wall, wave hello.', []), ('Do not solely decarburize the wall, wave hello.', []), ('Do not grab or decarburize the wall, wave hello.', ['wave()']), ('Do not grab the big red block or decarburize the wall, wave hello.', ['wave()']), ('Grab the red block, neither wave nor decarburize the wall.', ['walk_toward(target=red_block)', 'grab()']), ('Refrain from decarburizing the wall, wave hello.', ['wave()']), ('Avoid decarburizing the wall, wave hello.', ['wave()']), ('Skip decarburizing the wall, wave hello.', ['wave()']), ('The robots decarburize seams, wave hello.', []), ('The big robots decarburize seams, wave hello.', []), ('The robots quickly decarburize seams, wave hello.', []), ('Do not just decarburize the seam, wave hello.', ['wave()']), ('Do not now decarburize the seam, wave hello.', ['wave()']), ('Grab the red block near the glass decarburize bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children decarburize hides, wave hello.', []), ('The robots do decarburize hides, wave hello.', []), ('Do not grab the block, wave or decarburize the wall, stand up.', [])])
def test_decarburize_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or decarburize the wall.', []), ('Do not merely decarburize the wall, wave hello.', []), ('Do not simply decarburize the wall, wave hello.', []), ('Do not solely decarburize the wall, wave hello.', []), ('Do not grab or decarburize the wall, wave hello.', ['wave()']), ('Do not grab the big red block or decarburize the wall, wave hello.', ['wave()']), ('Grab the red block, neither wave nor decarburize the wall.', ['walk_toward(target=red_block)', 'grab()']), ('Refrain from decarburizing the wall, wave hello.', ['wave()']), ('Avoid decarburizing the wall, wave hello.', ['wave()']), ('Skip decarburizing the wall, wave hello.', ['wave()']), ('The robots in the lab decarburize seams, wave hello.', []), ('The robots that work decarburize seams, wave hello.', []), ('The police decarburize trays, wave hello.', []), ('The alumni decarburize trays, wave hello.', []), ('Do not grab the big red block near the blue box or decarburize the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly decarburized.', ['walk_toward(target=red_block)', 'grab()']), ('The robots decarburize seams, wave hello.', []), ('The big robots decarburize seams, wave hello.', []), ('The robots quickly decarburize seams, wave hello.', []), ('Do not just decarburize the seam, wave hello.', ['wave()']), ('Do not now decarburize the seam, wave hello.', ['wave()']), ('Grab the red block near the glass decarburize bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children decarburize hides, wave hello.', []), ('The robots do decarburize hides, wave hello.', []), ('Do not grab the block, wave or decarburize the wall, stand up.', []), ('The robots often decarburize seams, wave hello.', []), ('The robots together decarburize seams, wave hello.', [])])
def test_decarburize_clause_boundary_and_merely_controls(text, expected):
    assert _plan(text) == expected
