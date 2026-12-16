"""Bate instruction must not plan the rest and report success.

No whitelist skill can bate, so planning the rest of the instruction
would seal a successful episode for bating that never happened. The
planner must return no plan instead, while negated ("do not bate",
"without bating", coordinated "do not grab or bate"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old bate bin", "my red bate bin", "the freshly bated red block") --
and passive descriptions ("the red block that was bated", "was just
bated", "that got bated", "that is getting bated") plan exactly as
before, and stop still wins. "Do not only bate ..." stays an
instruction; "do not ever again bate ..." does not. The noun
exemption never covers a subject verb phrase ("The robot bates
the hide", "The robot must bate the hide"), while the demonstrative form
"Grab that freshly bated red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Bate the hide and wave hello.', 'Bating the hide, grab the red block.', 'Grab the red block, then bate the hide.', 'He bates the hide, wave hello.', 'Never wave, bate the hide and grab the red block.', 'Bate the hide, then stand up.'])
def test_bate_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not bate the hide, wave hello.', ['wave()']), ('Without bating the hide, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never bate the hide, wave hello.', ['wave()']), ('Do not ever bate the hide, wave hello.', ['wave()']), ('Cannot bate the hide, wave hello.', ['wave()']), ("Shouldn't bate the hide, wave hello.", ['wave()']), ('Do not quickly bate the hide, wave hello.', ['wave()']), ('Grab the red block near the bate bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red bate bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly bated red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old bate bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red bate bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was bated.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly bated.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got bated.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets bated every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting bated.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or bate the hide, stand up.', ['stand_up()']), ('Do not grab the big red block or bate the hide, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_bate():
    assert _plan('Stop bating the hide.') == ['stop()']


def test_bate_review_controls():
    assert _plan('Do not only bate the hide, wave hello.') == []
    assert _plan('Do not ever again bate the hide, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now bated.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just bated.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot bates the hide, wave hello.') == []
    assert _plan('The robot must bate the hide, wave hello.') == []
    assert _plan('Grab that freshly bated red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or bate the wall.', []), ('Do not merely bate the wall, wave hello.', []), ('Do not simply bate the wall, wave hello.', []), ('Do not grab or bate the wall, wave hello.', ['wave()']), ('Do not grab the big red block or bate the wall, wave hello.', ['wave()']), ('The robots bate seams, wave hello.', []), ('The big robots bate seams, wave hello.', []), ('The robots quickly bate seams, wave hello.', []), ('Do not just bate the seam, wave hello.', ['wave()']), ('Do not now bate the seam, wave hello.', ['wave()']), ('Grab the red block near the glass bate bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children bate hides, wave hello.', []), ('The robots do bate hides, wave hello.', []), ('Do not grab the block, wave or bate the wall, stand up.', [])])
def test_bate_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
