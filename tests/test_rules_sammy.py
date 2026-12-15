"""Sammy instruction must not plan the rest and report success.

No whitelist skill can sammy, so planning the rest of the instruction
would seal a successful episode for sammying that never happened. The
planner must return no plan instead, while negated ("do not sammy",
"without sammying", coordinated "do not grab or sammy"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old sammy bin", "my red sammy bin", "the freshly sammied red block") --
and passive descriptions ("the red block that was sammied", "was just
sammied", "that got sammied", "that is getting sammied") plan exactly as
before, and stop still wins. "Do not only sammy ..." stays an
instruction; "do not ever again sammy ..." does not. The noun
exemption never covers a subject verb phrase ("The robot sammies
the hide", "The robot must sammy the hide"), while the demonstrative form
"Grab that freshly sammied red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Sammy the hide and wave hello.', 'Sammying the hide, grab the red block.', 'Grab the red block, then sammy the hide.', 'He sammies the hide, wave hello.', 'Never wave, sammy the hide and grab the red block.', 'Sammy the hide, then stand up.'])
def test_sammy_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not sammy the hide, wave hello.', ['wave()']), ('Without sammying the hide, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never sammy the hide, wave hello.', ['wave()']), ('Do not ever sammy the hide, wave hello.', ['wave()']), ('Cannot sammy the hide, wave hello.', ['wave()']), ("Shouldn't sammy the hide, wave hello.", ['wave()']), ('Do not quickly sammy the hide, wave hello.', ['wave()']), ('Grab the red block near the sammy bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red sammy bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly sammied red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old sammy bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red sammy bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was sammied.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly sammied.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got sammied.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets sammied every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting sammied.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or sammy the hide, stand up.', ['stand_up()']), ('Do not grab the big red block or sammy the hide, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_sammy():
    assert _plan('Stop sammying the hide.') == ['stop()']


def test_sammy_review_controls():
    assert _plan('Do not only sammy the hide, wave hello.') == []
    assert _plan('Do not ever again sammy the hide, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now sammied.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just sammied.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot sammies the hide, wave hello.') == []
    assert _plan('The robot must sammy the hide, wave hello.') == []
    assert _plan('Grab that freshly sammied red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or sammy the wall.', []), ('Do not merely sammy the wall, wave hello.', []), ('Do not simply sammy the wall, wave hello.', []), ('Do not solely sammy the wall, wave hello.', []), ('Do not grab or sammy the wall, wave hello.', ['wave()']), ('Do not grab the big red block or sammy the wall, wave hello.', ['wave()']), ('Grab the red block, neither wave nor sammy the wall.', ['walk_toward(target=red_block)', 'grab()']), ('Refrain from sammying the wall, wave hello.', ['wave()']), ('Avoid sammying the wall, wave hello.', ['wave()']), ('Skip sammying the wall, wave hello.', ['wave()']), ('The robots sammy seams, wave hello.', []), ('The big robots sammy seams, wave hello.', []), ('The robots quickly sammy seams, wave hello.', []), ('Do not just sammy the seam, wave hello.', ['wave()']), ('Do not now sammy the seam, wave hello.', ['wave()']), ('Grab the red block near the glass sammy bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children sammy hides, wave hello.', []), ('The robots do sammy hides, wave hello.', []), ('Do not grab the block, wave or sammy the wall, stand up.', [])])
def test_sammy_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or sammy the wall.', []), ('Do not merely sammy the wall, wave hello.', []), ('Do not simply sammy the wall, wave hello.', []), ('Do not solely sammy the wall, wave hello.', []), ('Do not grab or sammy the wall, wave hello.', ['wave()']), ('Do not grab the big red block or sammy the wall, wave hello.', ['wave()']), ('Grab the red block, neither wave nor sammy the wall.', ['walk_toward(target=red_block)', 'grab()']), ('Refrain from sammying the wall, wave hello.', ['wave()']), ('Avoid sammying the wall, wave hello.', ['wave()']), ('Skip sammying the wall, wave hello.', ['wave()']), ('The robots in the lab sammy seams, wave hello.', []), ('The robots that work sammy seams, wave hello.', []), ('The police sammy trays, wave hello.', []), ('The alumni sammy trays, wave hello.', []), ('Do not grab the big red block near the blue box or sammy the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly sammied.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently sammied.', ['walk_toward(target=red_block)', 'grab()']), ('Sammying is slow, wave hello.', ['wave()']), ('Sammy bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('The robots sammy seams, wave hello.', []), ('The big robots sammy seams, wave hello.', []), ('The robots quickly sammy seams, wave hello.', []), ('Do not just sammy the seam, wave hello.', ['wave()']), ('Do not now sammy the seam, wave hello.', ['wave()']), ('Grab the red block near the glass sammy bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children sammy hides, wave hello.', []), ('The robots do sammy hides, wave hello.', []), ('Do not grab the block, wave or sammy the wall, stand up.', []), ('The robots often sammy seams, wave hello.', []), ('The robots together sammy seams, wave hello.', [])])
def test_sammy_clause_boundary_and_merely_controls(text, expected):
    assert _plan(text) == expected
