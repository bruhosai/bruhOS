"""Zest instruction must not plan the rest and report success.

No whitelist skill can zest, so planning the rest of the instruction
would seal a successful episode for zesting that never happened. The
planner must return no plan instead, while negated ("do not zest",
"without zesting", coordinated "do not grab or zest"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old zest bin", "my red zest bin", "the freshly zested red block") --
and passive descriptions ("the red block that was zested", "was just
zested", "that got zested", "that is getting zested") plan exactly as
before, and stop still wins. "Do not only zest ..." stays an
instruction; "do not ever again zest ..." does not. The noun
exemption never covers a subject verb phrase ("The robot zests
the lemon", "The robot must zest the lemon"), while the demonstrative form
"Grab that freshly zested red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Zest the lemon and wave hello.', 'Zesting the lemon, grab the red block.', 'Grab the red block, then zest the lemon.', 'He zests the lemon, wave hello.', 'Never wave, zest the lemon and grab the red block.', 'Zest the lemon, then stand up.'])
def test_zest_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not zest the lemon, wave hello.', ['wave()']), ('Without zesting the lemon, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never zest the lemon, wave hello.', ['wave()']), ('Do not ever zest the lemon, wave hello.', ['wave()']), ('Cannot zest the lemon, wave hello.', ['wave()']), ("Shouldn't zest the lemon, wave hello.", ['wave()']), ('Do not quickly zest the lemon, wave hello.', ['wave()']), ('Grab the red block near the zest bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red zest bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly zested red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old zest bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red zest bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was zested.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly zested.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got zested.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets zested every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting zested.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or zest the lemon, stand up.', ['stand_up()']), ('Do not grab the big red block or zest the lemon, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_zest():
    assert _plan('Stop zesting the lemon.') == ['stop()']


def test_zest_review_controls():
    assert _plan('Do not only zest the lemon, wave hello.') == []
    assert _plan('Do not ever again zest the lemon, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now zested.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just zested.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot zests the lemon, wave hello.') == []
    assert _plan('The robot must zest the lemon, wave hello.') == []
    assert _plan('Grab that freshly zested red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or zest the wall.', []), ('Do not merely zest the wall, wave hello.', []), ('Do not simply zest the wall, wave hello.', []), ('Do not grab or zest the wall, wave hello.', ['wave()']), ('Do not grab the big red block or zest the wall, wave hello.', ['wave()']), ('The robots zest seams, wave hello.', []), ('The big robots zest seams, wave hello.', []), ('The robots quickly zest seams, wave hello.', []), ('Do not just zest the seam, wave hello.', ['wave()']), ('Do not now zest the seam, wave hello.', ['wave()']), ('Grab the red block near the glass zest bin.', ['walk_toward(target=red_block)', 'grab()'])])
def test_zest_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected


@pytest.mark.parametrize("text,expected", [('The children zest oysters, wave hello.', []), ('The people zest seams, wave hello.', []), ('Do not grab the block, wave or zest the wall, stand up.', []), ('Grab the red block near the red shiny new bright big round small old heavy zest bin.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab the big red block or zest the wall, wave hello.', ['wave()']), ('Do not wave or zest the wall, stand up.', ['stand_up()'])])
def test_zest_irregular_plural_comma_clause_modifier_cap(text, expected):
    assert _plan(text) == expected
