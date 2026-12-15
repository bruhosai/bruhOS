"""Liquate instruction must not plan the rest and report success.

No whitelist skill can liquate, so planning the rest of the instruction
would seal a successful episode for liquating that never happened. The
planner must return no plan instead, while negated ("do not liquate",
"without liquating", coordinated "do not grab or liquate"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old liquate bin", "my red liquate bin", "the freshly liquated red block") --
and passive descriptions ("the red block that was liquated", "was just
liquated", "that got liquated", "that is getting liquated") plan exactly as
before, and stop still wins. "Do not only liquate ..." stays an
instruction; "do not ever again liquate ..." does not. The noun
exemption never covers a subject verb phrase ("The robot liquates
the alloy", "The robot must liquate the alloy"), while the demonstrative form
"Grab that freshly liquated red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Liquate the alloy and wave hello.', 'Liquating the alloy, grab the red block.', 'Grab the red block, then liquate the alloy.', 'He liquates the alloy, wave hello.', 'Never wave, liquate the alloy and grab the red block.', 'Liquate the alloy, then stand up.'])
def test_liquate_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not liquate the alloy, wave hello.', ['wave()']), ('Without liquating the alloy, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never liquate the alloy, wave hello.', ['wave()']), ('Do not ever liquate the alloy, wave hello.', ['wave()']), ('Cannot liquate the alloy, wave hello.', ['wave()']), ("Shouldn't liquate the alloy, wave hello.", ['wave()']), ('Do not quickly liquate the alloy, wave hello.', ['wave()']), ('Grab the red block near the liquate bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red liquate bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly liquated red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old liquate bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red liquate bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was liquated.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly liquated.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got liquated.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets liquated every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting liquated.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or liquate the alloy, stand up.', ['stand_up()']), ('Do not grab the big red block or liquate the alloy, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_liquate():
    assert _plan('Stop liquating the alloy.') == ['stop()']


def test_liquate_review_controls():
    assert _plan('Do not only liquate the alloy, wave hello.') == []
    assert _plan('Do not ever again liquate the alloy, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now liquated.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just liquated.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot liquates the alloy, wave hello.') == []
    assert _plan('The robot must liquate the alloy, wave hello.') == []
    assert _plan('Grab that freshly liquated red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or liquate the wall.', []), ('Do not merely liquate the wall, wave hello.', []), ('Do not simply liquate the wall, wave hello.', []), ('Do not solely liquate the wall, wave hello.', []), ('Do not grab or liquate the wall, wave hello.', ['wave()']), ('Do not grab the big red block or liquate the wall, wave hello.', ['wave()']), ('Grab the red block, neither wave nor liquate the wall.', ['walk_toward(target=red_block)', 'grab()']), ('Refrain from liquating the wall, wave hello.', ['wave()']), ('Avoid liquating the wall, wave hello.', ['wave()']), ('Skip liquating the wall, wave hello.', ['wave()']), ('The robots liquate seams, wave hello.', []), ('The big robots liquate seams, wave hello.', []), ('The robots quickly liquate seams, wave hello.', []), ('Do not just liquate the seam, wave hello.', ['wave()']), ('Do not now liquate the seam, wave hello.', ['wave()']), ('Grab the red block near the glass liquate bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children liquate hides, wave hello.', []), ('The robots do liquate hides, wave hello.', []), ('Do not grab the block, wave or liquate the wall, stand up.', [])])
def test_liquate_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or liquate the wall.', []), ('Do not merely liquate the wall, wave hello.', []), ('Do not simply liquate the wall, wave hello.', []), ('Do not solely liquate the wall, wave hello.', []), ('Do not grab or liquate the wall, wave hello.', ['wave()']), ('Do not grab the big red block or liquate the wall, wave hello.', ['wave()']), ('Grab the red block, neither wave nor liquate the wall.', ['walk_toward(target=red_block)', 'grab()']), ('Refrain from liquating the wall, wave hello.', ['wave()']), ('Avoid liquating the wall, wave hello.', ['wave()']), ('Skip liquating the wall, wave hello.', ['wave()']), ('The robots in the lab liquate seams, wave hello.', []), ('The robots that work liquate seams, wave hello.', []), ('The police liquate trays, wave hello.', []), ('The alumni liquate trays, wave hello.', []), ('Do not grab the big red block near the blue box or liquate the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly liquated.', ['walk_toward(target=red_block)', 'grab()']), ('The robots liquate seams, wave hello.', []), ('The big robots liquate seams, wave hello.', []), ('The robots quickly liquate seams, wave hello.', []), ('Do not just liquate the seam, wave hello.', ['wave()']), ('Do not now liquate the seam, wave hello.', ['wave()']), ('Grab the red block near the glass liquate bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children liquate hides, wave hello.', []), ('The robots do liquate hides, wave hello.', []), ('Do not grab the block, wave or liquate the wall, stand up.', []), ('The robots often liquate seams, wave hello.', []), ('The robots together liquate seams, wave hello.', [])])
def test_liquate_clause_boundary_and_merely_controls(text, expected):
    assert _plan(text) == expected
