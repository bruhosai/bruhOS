"""Austenitize instruction must not plan the rest and report success.

No whitelist skill can austenitize, so planning the rest of the instruction
would seal a successful episode for austenitizing that never happened. The
planner must return no plan instead, while negated ("do not austenitize",
"without austenitizing", coordinated "do not grab or austenitize"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old austenitize bin", "my red austenitize bin", "the freshly austenitized red block") --
and passive descriptions ("the red block that was austenitized", "was just
austenitized", "that got austenitized", "that is getting austenitized") plan exactly as
before, and stop still wins. "Do not only austenitize ..." stays an
instruction; "do not ever again austenitize ..." does not. The noun
exemption never covers a subject verb phrase ("The robot austenitizes
the steel", "The robot must austenitize the steel"), while the demonstrative form
"Grab that freshly austenitized red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Austenitize the steel and wave hello.', 'Austenitizing the steel, grab the red block.', 'Grab the red block, then austenitize the steel.', 'He austenitizes the steel, wave hello.', 'Never wave, austenitize the steel and grab the red block.', 'Austenitize the steel, then stand up.'])
def test_austenitize_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not austenitize the steel, wave hello.', ['wave()']), ('Without austenitizing the steel, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never austenitize the steel, wave hello.', ['wave()']), ('Do not ever austenitize the steel, wave hello.', ['wave()']), ('Cannot austenitize the steel, wave hello.', ['wave()']), ("Shouldn't austenitize the steel, wave hello.", ['wave()']), ('Do not quickly austenitize the steel, wave hello.', ['wave()']), ('Grab the red block near the austenitize bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red austenitize bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly austenitized red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old austenitize bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red austenitize bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was austenitized.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly austenitized.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got austenitized.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets austenitized every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting austenitized.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or austenitize the steel, stand up.', ['stand_up()']), ('Do not grab the big red block or austenitize the steel, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_austenitize():
    assert _plan('Stop austenitizing the steel.') == ['stop()']


def test_austenitize_review_controls():
    assert _plan('Do not only austenitize the steel, wave hello.') == []
    assert _plan('Do not ever again austenitize the steel, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now austenitized.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just austenitized.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot austenitizes the steel, wave hello.') == []
    assert _plan('The robot must austenitize the steel, wave hello.') == []
    assert _plan('Grab that freshly austenitized red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or austenitize the wall.', []), ('Do not merely austenitize the wall, wave hello.', []), ('Do not simply austenitize the wall, wave hello.', []), ('Do not solely austenitize the wall, wave hello.', []), ('Do not grab or austenitize the wall, wave hello.', ['wave()']), ('Do not grab the big red block or austenitize the wall, wave hello.', ['wave()']), ('Grab the red block, neither wave nor austenitize the wall.', ['walk_toward(target=red_block)', 'grab()']), ('Refrain from austenitizing the wall, wave hello.', ['wave()']), ('Avoid austenitizing the wall, wave hello.', ['wave()']), ('Skip austenitizing the wall, wave hello.', ['wave()']), ('The robots austenitize seams, wave hello.', []), ('The big robots austenitize seams, wave hello.', []), ('The robots quickly austenitize seams, wave hello.', []), ('Do not just austenitize the seam, wave hello.', ['wave()']), ('Do not now austenitize the seam, wave hello.', ['wave()']), ('Grab the red block near the glass austenitize bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children austenitize hides, wave hello.', []), ('The robots do austenitize hides, wave hello.', []), ('Do not grab the block, wave or austenitize the wall, stand up.', [])])
def test_austenitize_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or austenitize the wall.', []), ('Do not merely austenitize the wall, wave hello.', []), ('Do not simply austenitize the wall, wave hello.', []), ('Do not solely austenitize the wall, wave hello.', []), ('Do not grab or austenitize the wall, wave hello.', ['wave()']), ('Do not grab the big red block or austenitize the wall, wave hello.', ['wave()']), ('Grab the red block, neither wave nor austenitize the wall.', ['walk_toward(target=red_block)', 'grab()']), ('Refrain from austenitizing the wall, wave hello.', ['wave()']), ('Avoid austenitizing the wall, wave hello.', ['wave()']), ('Skip austenitizing the wall, wave hello.', ['wave()']), ('The robots in the lab austenitize seams, wave hello.', []), ('The robots that work austenitize seams, wave hello.', []), ('The police austenitize trays, wave hello.', []), ('The alumni austenitize trays, wave hello.', []), ('Do not grab the big red block near the blue box or austenitize the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly austenitized.', ['walk_toward(target=red_block)', 'grab()']), ('The robots austenitize seams, wave hello.', []), ('The big robots austenitize seams, wave hello.', []), ('The robots quickly austenitize seams, wave hello.', []), ('Do not just austenitize the seam, wave hello.', ['wave()']), ('Do not now austenitize the seam, wave hello.', ['wave()']), ('Grab the red block near the glass austenitize bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children austenitize hides, wave hello.', []), ('The robots do austenitize hides, wave hello.', []), ('Do not grab the block, wave or austenitize the wall, stand up.', []), ('The robots often austenitize seams, wave hello.', []), ('The robots together austenitize seams, wave hello.', [])])
def test_austenitize_clause_boundary_and_merely_controls(text, expected):
    assert _plan(text) == expected
