"""Geld instruction must not plan the rest and report success.

No whitelist skill can geld, so planning the rest of the instruction
would seal a successful episode for gelding that never happened. The
planner must return no plan instead, while negated ("do not geld",
"without gelding", coordinated "do not grab or geld"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old geld bin", "my red geld bin", "the freshly gelded red block") --
and passive descriptions ("the red block that was gelded", "was just
gelded", "that got gelded", "that is getting gelded") plan exactly as
before, and stop still wins. "Do not only geld ..." stays an
instruction; "do not ever again geld ..." does not. The noun
exemption never covers a subject verb phrase ("The robot gelds
the horse", "The robot must geld the horse"), while the demonstrative form
"Grab that freshly gelded red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Geld the horse and wave hello.', 'Gelding the horse, grab the red block.', 'Grab the red block, then geld the horse.', 'He gelds the horse, wave hello.', 'Never wave, geld the horse and grab the red block.', 'Geld the horse, then stand up.'])
def test_geld_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not geld the horse, wave hello.', ['wave()']), ('Without gelding the horse, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never geld the horse, wave hello.', ['wave()']), ('Do not ever geld the horse, wave hello.', ['wave()']), ('Cannot geld the horse, wave hello.', ['wave()']), ("Shouldn't geld the horse, wave hello.", ['wave()']), ('Do not quickly geld the horse, wave hello.', ['wave()']), ('Grab the red block near the geld bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red geld bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly gelded red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old geld bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red geld bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was gelded.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly gelded.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got gelded.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets gelded every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting gelded.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or geld the horse, stand up.', ['stand_up()']), ('Do not grab the big red block or geld the horse, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_geld():
    assert _plan('Stop gelding the horse.') == ['stop()']


def test_geld_review_controls():
    assert _plan('Do not only geld the horse, wave hello.') == []
    assert _plan('Do not ever again geld the horse, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now gelded.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just gelded.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot gelds the horse, wave hello.') == []
    assert _plan('The robot must geld the horse, wave hello.') == []
    assert _plan('Grab that freshly gelded red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or geld the wall.', []), ('Do not merely geld the wall, wave hello.', []), ('Do not simply geld the wall, wave hello.', []), ('Do not grab or geld the wall, wave hello.', ['wave()']), ('Do not grab the big red block or geld the wall, wave hello.', ['wave()']), ('The robots geld seams, wave hello.', []), ('The big robots geld seams, wave hello.', []), ('The robots quickly geld seams, wave hello.', []), ('Do not just geld the seam, wave hello.', ['wave()']), ('Do not now geld the seam, wave hello.', ['wave()']), ('Grab the red block near the glass geld bin.', ['walk_toward(target=red_block)', 'grab()'])])
def test_geld_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected


@pytest.mark.parametrize("text,expected", [('The children geld oysters, wave hello.', []), ('The people geld seams, wave hello.', []), ('Do not grab the block, wave or geld the wall, stand up.', []), ('Grab the red block near the red shiny new bright big round small old heavy geld bin.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab the big red block or geld the wall, wave hello.', ['wave()']), ('Do not wave or geld the wall, stand up.', ['stand_up()'])])
def test_geld_irregular_plural_comma_clause_modifier_cap(text, expected):
    assert _plan(text) == expected
