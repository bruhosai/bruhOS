"""Brunoise instruction must not plan the rest and report success.

No whitelist skill can brunoise, so planning the rest of the instruction
would seal a successful episode for brunoising that never happened. The
planner must return no plan instead, while negated ("do not brunoise",
"without brunoising", coordinated "do not grab or brunoise"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old brunoise bin", "my red brunoise bin", "the freshly brunoised red block") --
and passive descriptions ("the red block that was brunoised", "was just
brunoised", "that got brunoised", "that is getting brunoised") plan exactly as
before, and stop still wins. "Do not only brunoise ..." stays an
instruction; "do not ever again brunoise ..." does not. The noun
exemption never covers a subject verb phrase ("The robot brunoises
the carrots", "The robot must brunoise the carrots"), while the demonstrative form
"Grab that freshly brunoised red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Brunoise the carrots and wave hello.', 'Brunoising the carrots, grab the red block.', 'Grab the red block, then brunoise the carrots.', 'He brunoises the carrots, wave hello.', 'Never wave, brunoise the carrots and grab the red block.', 'Brunoise the carrots, then stand up.'])
def test_brunoise_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not brunoise the carrots, wave hello.', ['wave()']), ('Without brunoising the carrots, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never brunoise the carrots, wave hello.', ['wave()']), ('Do not ever brunoise the carrots, wave hello.', ['wave()']), ('Cannot brunoise the carrots, wave hello.', ['wave()']), ("Shouldn't brunoise the carrots, wave hello.", ['wave()']), ('Do not quickly brunoise the carrots, wave hello.', ['wave()']), ('Grab the red block near the brunoise bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red brunoise bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly brunoised red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old brunoise bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red brunoise bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was brunoised.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly brunoised.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got brunoised.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets brunoised every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting brunoised.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or brunoise the carrots, stand up.', ['stand_up()']), ('Do not grab the big red block or brunoise the carrots, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_brunoise():
    assert _plan('Stop brunoising the carrots.') == ['stop()']


def test_brunoise_review_controls():
    assert _plan('Do not only brunoise the carrots, wave hello.') == []
    assert _plan('Do not ever again brunoise the carrots, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now brunoised.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just brunoised.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot brunoises the carrots, wave hello.') == []
    assert _plan('The robot must brunoise the carrots, wave hello.') == []
    assert _plan('Grab that freshly brunoised red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or brunoise the wall.', []), ('Do not merely brunoise the wall, wave hello.', []), ('Do not simply brunoise the wall, wave hello.', []), ('Do not grab or brunoise the wall, wave hello.', ['wave()']), ('Do not grab the big red block or brunoise the wall, wave hello.', ['wave()']), ('The robots brunoise seams, wave hello.', []), ('The big robots brunoise seams, wave hello.', []), ('The robots quickly brunoise seams, wave hello.', []), ('Do not just brunoise the seam, wave hello.', ['wave()']), ('Do not now brunoise the seam, wave hello.', ['wave()']), ('Grab the red block near the glass brunoise bin.', ['walk_toward(target=red_block)', 'grab()'])])
def test_brunoise_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
