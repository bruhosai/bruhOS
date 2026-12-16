"""Chromate instruction must not plan the rest and report success.

No whitelist skill can chromate, so planning the rest of the instruction
would seal a successful episode for chromating that never happened. The
planner must return no plan instead, while negated ("do not chromate",
"without chromating", coordinated "do not grab or chromate"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old chromate bin", "my red chromate bin", "the freshly chromated red block") --
and passive descriptions ("the red block that was chromated", "was just
chromated", "that got chromated", "that is getting chromated") plan exactly as
before, and stop still wins. "Do not only chromate ..." stays an
instruction; "do not ever again chromate ..." does not. The noun
exemption never covers a subject verb phrase ("The robot chromates
the steel", "The robot must chromate the steel"), while the demonstrative form
"Grab that freshly chromated red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Chromate the steel and wave hello.', 'Chromating the steel, grab the red block.', 'Grab the red block, then chromate the steel.', 'He chromates the steel, wave hello.', 'Never wave, chromate the steel and grab the red block.', 'Chromate the steel, then stand up.'])
def test_chromate_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not chromate the steel, wave hello.', ['wave()']), ('Without chromating the steel, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never chromate the steel, wave hello.', ['wave()']), ('Do not ever chromate the steel, wave hello.', ['wave()']), ('Cannot chromate the steel, wave hello.', ['wave()']), ("Shouldn't chromate the steel, wave hello.", ['wave()']), ('Do not quickly chromate the steel, wave hello.', ['wave()']), ('Grab the red block near the chromate bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red chromate bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly chromated red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old chromate bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red chromate bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was chromated.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly chromated.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got chromated.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets chromated every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting chromated.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or chromate the steel, stand up.', ['stand_up()']), ('Do not grab the big red block or chromate the steel, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_chromate():
    assert _plan('Stop chromating the steel.') == ['stop()']


def test_chromate_review_controls():
    assert _plan('Do not only chromate the steel, wave hello.') == []
    assert _plan('Do not ever again chromate the steel, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now chromated.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just chromated.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot chromates the steel, wave hello.') == []
    assert _plan('The robot must chromate the steel, wave hello.') == []
    assert _plan('Grab that freshly chromated red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('The robots chromate seams, wave hello.', []), ('The big robots chromate seams, wave hello.', []), ('The robots quickly chromate seams, wave hello.', []), ('Do not just chromate the seam, wave hello.', ['wave()']), ('Do not now chromate the seam, wave hello.', ['wave()']), ('Grab the red block near the glass chromate bin.', ['walk_toward(target=red_block)', 'grab()'])])
def test_chromate_plural_subject_and_just_negation_controls(text, expected):
    assert _plan(text) == expected


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or chromate the wall.', []), ('Do not merely chromate the wall, wave hello.', []), ('Do not simply chromate the wall, wave hello.', []), ('Do not grab or chromate the wall, wave hello.', ['wave()']), ('Do not grab the big red block or chromate the wall, wave hello.', ['wave()']), ('The robots chromate seams, wave hello.', []), ('The big robots chromate seams, wave hello.', []), ('The robots quickly chromate seams, wave hello.', []), ('Do not just chromate the seam, wave hello.', ['wave()']), ('Do not now chromate the seam, wave hello.', ['wave()']), ('Grab the red block near the glass chromate bin.', ['walk_toward(target=red_block)', 'grab()'])])
def test_chromate_clause_boundary_and_merely_controls(text, expected):
    assert _plan(text) == expected
