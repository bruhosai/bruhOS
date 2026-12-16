"""Welt instruction must not plan the rest and report success.

No whitelist skill can welt, so planning the rest of the instruction
would seal a successful episode for welting that never happened. The
planner must return no plan instead, while negated ("do not welt",
"without welting", coordinated "do not grab or welt"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old welt bin", "my red welt bin", "the freshly welted red block") --
and passive descriptions ("the red block that was welted", "was just
welted", "that got welted", "that is getting welted") plan exactly as
before, and stop still wins. "Do not only welt ..." stays an
instruction; "do not ever again welt ..." does not. The noun
exemption never covers a subject verb phrase ("The robot welts
the shoe", "The robot must welt the shoe"), while the demonstrative form
"Grab that freshly welted red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Welt the shoe and wave hello.', 'Welting the shoe, grab the red block.', 'Grab the red block, then welt the shoe.', 'He welts the shoe, wave hello.', 'Never wave, welt the shoe and grab the red block.', 'Welt the shoe, then stand up.'])
def test_welt_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not welt the shoe, wave hello.', ['wave()']), ('Without welting the shoe, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never welt the shoe, wave hello.', ['wave()']), ('Do not ever welt the shoe, wave hello.', ['wave()']), ('Cannot welt the shoe, wave hello.', ['wave()']), ("Shouldn't welt the shoe, wave hello.", ['wave()']), ('Do not quickly welt the shoe, wave hello.', ['wave()']), ('Grab the red block near the welt bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red welt bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly welted red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old welt bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red welt bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was welted.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly welted.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got welted.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets welted every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting welted.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or welt the shoe, stand up.', ['stand_up()']), ('Do not grab the big red block or welt the shoe, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_welt():
    assert _plan('Stop welting the shoe.') == ['stop()']


def test_welt_review_controls():
    assert _plan('Do not only welt the shoe, wave hello.') == []
    assert _plan('Do not ever again welt the shoe, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now welted.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just welted.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot welts the shoe, wave hello.') == []
    assert _plan('The robot must welt the shoe, wave hello.') == []
    assert _plan('Grab that freshly welted red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or welt the wall.', []), ('Do not merely welt the wall, wave hello.', []), ('Do not simply welt the wall, wave hello.', []), ('Do not solely welt the wall, wave hello.', []), ('Do not grab or welt the wall, wave hello.', ['wave()']), ('Do not grab the big red block or welt the wall, wave hello.', ['wave()']), ('The robots welt seams, wave hello.', []), ('The big robots welt seams, wave hello.', []), ('The robots quickly welt seams, wave hello.', []), ('Do not just welt the seam, wave hello.', ['wave()']), ('Do not now welt the seam, wave hello.', ['wave()']), ('Grab the red block near the glass welt bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children welt hides, wave hello.', []), ('The robots do welt hides, wave hello.', []), ('Do not grab the block, wave or welt the wall, stand up.', [])])
def test_welt_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
