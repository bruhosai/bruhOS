"""Retan instruction must not plan the rest and report success.

No whitelist skill can retan, so planning the rest of the instruction
would seal a successful episode for retanning that never happened. The
planner must return no plan instead, while negated ("do not retan",
"without retanning", coordinated "do not grab or retan"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old retan bin", "my red retan bin", "the freshly retanned red block") --
and passive descriptions ("the red block that was retanned", "was just
retanned", "that got retanned", "that is getting retanned") plan exactly as
before, and stop still wins. "Do not only retan ..." stays an
instruction; "do not ever again retan ..." does not. The noun
exemption never covers a subject verb phrase ("The robot retans
the hide", "The robot must retan the hide"), while the demonstrative form
"Grab that freshly retanned red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Retan the hide and wave hello.', 'Retanning the hide, grab the red block.', 'Grab the red block, then retan the hide.', 'He retans the hide, wave hello.', 'Never wave, retan the hide and grab the red block.', 'Retan the hide, then stand up.'])
def test_retan_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not retan the hide, wave hello.', ['wave()']), ('Without retanning the hide, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never retan the hide, wave hello.', ['wave()']), ('Do not ever retan the hide, wave hello.', ['wave()']), ('Cannot retan the hide, wave hello.', ['wave()']), ("Shouldn't retan the hide, wave hello.", ['wave()']), ('Do not quickly retan the hide, wave hello.', ['wave()']), ('Grab the red block near the retan bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red retan bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly retanned red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old retan bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red retan bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was retanned.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly retanned.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got retanned.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets retanned every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting retanned.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or retan the hide, stand up.', ['stand_up()']), ('Do not grab the big red block or retan the hide, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_retan():
    assert _plan('Stop retanning the hide.') == ['stop()']


def test_retan_review_controls():
    assert _plan('Do not only retan the hide, wave hello.') == []
    assert _plan('Do not ever again retan the hide, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now retanned.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just retanned.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot retans the hide, wave hello.') == []
    assert _plan('The robot must retan the hide, wave hello.') == []
    assert _plan('Grab that freshly retanned red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or retan the wall.', []), ('Do not merely retan the wall, wave hello.', []), ('Do not simply retan the wall, wave hello.', []), ('Do not solely retan the wall, wave hello.', []), ('Do not grab or retan the wall, wave hello.', ['wave()']), ('Do not grab the big red block or retan the wall, wave hello.', ['wave()']), ('Grab the red block, neither wave nor retan the wall.', ['walk_toward(target=red_block)', 'grab()']), ('Refrain from retanning the wall, wave hello.', ['wave()']), ('Avoid retanning the wall, wave hello.', ['wave()']), ('Skip retanning the wall, wave hello.', ['wave()']), ('The robots retan seams, wave hello.', []), ('The big robots retan seams, wave hello.', []), ('The robots quickly retan seams, wave hello.', []), ('Do not just retan the seam, wave hello.', ['wave()']), ('Do not now retan the seam, wave hello.', ['wave()']), ('Grab the red block near the glass retan bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children retan hides, wave hello.', []), ('The robots do retan hides, wave hello.', []), ('Do not grab the block, wave or retan the wall, stand up.', [])])
def test_retan_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or retan the wall.', []), ('Do not merely retan the wall, wave hello.', []), ('Do not simply retan the wall, wave hello.', []), ('Do not solely retan the wall, wave hello.', []), ('Do not grab or retan the wall, wave hello.', ['wave()']), ('Do not grab the big red block or retan the wall, wave hello.', ['wave()']), ('Grab the red block, neither wave nor retan the wall.', ['walk_toward(target=red_block)', 'grab()']), ('Refrain from retanning the wall, wave hello.', ['wave()']), ('Avoid retanning the wall, wave hello.', ['wave()']), ('Skip retanning the wall, wave hello.', ['wave()']), ('The robots in the lab retan seams, wave hello.', []), ('The robots that work retan seams, wave hello.', []), ('The police retan trays, wave hello.', []), ('The alumni retan trays, wave hello.', []), ('Do not grab the big red block near the blue box or retan the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly retanned.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently retanned.', ['walk_toward(target=red_block)', 'grab()']), ('Retanning is slow, wave hello.', ['wave()']), ('Retan bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('The robots retan seams, wave hello.', []), ('The big robots retan seams, wave hello.', []), ('The robots quickly retan seams, wave hello.', []), ('Do not just retan the seam, wave hello.', ['wave()']), ('Do not now retan the seam, wave hello.', ['wave()']), ('Grab the red block near the glass retan bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children retan hides, wave hello.', []), ('The robots do retan hides, wave hello.', []), ('Do not grab the block, wave or retan the wall, stand up.', []), ('The robots often retan seams, wave hello.', []), ('The robots together retan seams, wave hello.', [])])
def test_retan_clause_boundary_and_merely_controls(text, expected):
    assert _plan(text) == expected
