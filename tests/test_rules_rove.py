"""Rove instruction must not plan the rest and report success.

No whitelist skill can rove, so planning the rest of the instruction
would seal a successful episode for roving that never happened. The
planner must return no plan instead, while negated ("do not rove",
"without roving", coordinated "do not grab or rove"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old rove bin", "my red rove bin", "the freshly roved red block") --
and passive descriptions ("the red block that was roved", "was just
roved", "that got roved", "that is getting roved") plan exactly as
before, and stop still wins. "Do not only rove ..." stays an
instruction; "do not ever again rove ..." does not. The noun
exemption never covers a subject verb phrase ("The robot roves
the wool", "The robot must rove the wool"), while the demonstrative form
"Grab that freshly roved red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Rove the wool and wave hello.', 'Roving the wool, grab the red block.', 'Grab the red block, then rove the wool.', 'He roves the wool, wave hello.', 'Never wave, rove the wool and grab the red block.', 'Rove the wool, then stand up.'])
def test_rove_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not rove the wool, wave hello.', ['wave()']), ('Without roving the wool, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never rove the wool, wave hello.', ['wave()']), ('Do not ever rove the wool, wave hello.', ['wave()']), ('Cannot rove the wool, wave hello.', ['wave()']), ("Shouldn't rove the wool, wave hello.", ['wave()']), ('Do not quickly rove the wool, wave hello.', ['wave()']), ('Grab the red block near the rove bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red rove bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly roved red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old rove bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red rove bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was roved.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly roved.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got roved.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets roved every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting roved.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or rove the wool, stand up.', ['stand_up()']), ('Do not grab the big red block or rove the wool, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_rove():
    assert _plan('Stop roving the wool.') == ['stop()']


def test_rove_review_controls():
    assert _plan('Do not only rove the wool, wave hello.') == []
    assert _plan('Do not ever again rove the wool, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now roved.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just roved.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot roves the wool, wave hello.') == []
    assert _plan('The robot must rove the wool, wave hello.') == []
    assert _plan('Grab that freshly roved red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or rove the wall.', []), ('Do not merely rove the wall, wave hello.', []), ('Do not simply rove the wall, wave hello.', []), ('Do not solely rove the wall, wave hello.', []), ('Do not grab or rove the wall, wave hello.', ['wave()']), ('Do not grab the big red block or rove the wall, wave hello.', ['wave()']), ('Grab the red block, neither wave nor rove the wall.', ['walk_toward(target=red_block)', 'grab()']), ('Refrain from roving the wall, wave hello.', ['wave()']), ('Avoid roving the wall, wave hello.', ['wave()']), ('Skip roving the wall, wave hello.', ['wave()']), ('The robots rove seams, wave hello.', []), ('The big robots rove seams, wave hello.', []), ('The robots quickly rove seams, wave hello.', []), ('Do not just rove the seam, wave hello.', ['wave()']), ('Do not now rove the seam, wave hello.', ['wave()']), ('Grab the red block near the glass rove bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children rove hides, wave hello.', []), ('The robots do rove hides, wave hello.', []), ('Do not grab the block, wave or rove the wall, stand up.', [])])
def test_rove_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or rove the wall.', []), ('Do not merely rove the wall, wave hello.', []), ('Do not simply rove the wall, wave hello.', []), ('Do not solely rove the wall, wave hello.', []), ('Do not grab or rove the wall, wave hello.', ['wave()']), ('Do not grab the big red block or rove the wall, wave hello.', ['wave()']), ('Grab the red block, neither wave nor rove the wall.', ['walk_toward(target=red_block)', 'grab()']), ('Refrain from roving the wall, wave hello.', ['wave()']), ('Avoid roving the wall, wave hello.', ['wave()']), ('Skip roving the wall, wave hello.', ['wave()']), ('The robots in the lab rove seams, wave hello.', []), ('The robots that work rove seams, wave hello.', []), ('The police rove trays, wave hello.', []), ('The alumni rove trays, wave hello.', []), ('Do not grab the big red block near the blue box or rove the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly roved.', ['walk_toward(target=red_block)', 'grab()']), ('The robots rove seams, wave hello.', []), ('The big robots rove seams, wave hello.', []), ('The robots quickly rove seams, wave hello.', []), ('Do not just rove the seam, wave hello.', ['wave()']), ('Do not now rove the seam, wave hello.', ['wave()']), ('Grab the red block near the glass rove bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children rove hides, wave hello.', []), ('The robots do rove hides, wave hello.', []), ('Do not grab the block, wave or rove the wall, stand up.', []), ('The robots often rove seams, wave hello.', []), ('The robots together rove seams, wave hello.', [])])
def test_rove_clause_boundary_and_merely_controls(text, expected):
    assert _plan(text) == expected
