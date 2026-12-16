"""Flesh instruction must not plan the rest and report success.

No whitelist skill can flesh, so planning the rest of the instruction
would seal a successful episode for fleshing that never happened. The
planner must return no plan instead, while negated ("do not flesh",
"without fleshing", coordinated "do not grab or flesh"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old flesh bin", "my red flesh bin", "the freshly fleshed red block") --
and passive descriptions ("the red block that was fleshed", "was just
fleshed", "that got fleshed", "that is getting fleshed") plan exactly as
before, and stop still wins. "Do not only flesh ..." stays an
instruction; "do not ever again flesh ..." does not. The noun
exemption never covers a subject verb phrase ("The robot fleshes
the hide", "The robot must flesh the hide"), while the demonstrative form
"Grab that freshly fleshed red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Flesh the hide and wave hello.', 'Fleshing the hide, grab the red block.', 'Grab the red block, then flesh the hide.', 'He fleshes the hide, wave hello.', 'Never wave, flesh the hide and grab the red block.', 'Flesh the hide, then stand up.'])
def test_flesh_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not flesh the hide, wave hello.', ['wave()']), ('Without fleshing the hide, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never flesh the hide, wave hello.', ['wave()']), ('Do not ever flesh the hide, wave hello.', ['wave()']), ('Cannot flesh the hide, wave hello.', ['wave()']), ("Shouldn't flesh the hide, wave hello.", ['wave()']), ('Do not quickly flesh the hide, wave hello.', ['wave()']), ('Grab the red block near the flesh bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red flesh bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly fleshed red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old flesh bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red flesh bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was fleshed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly fleshed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got fleshed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets fleshed every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting fleshed.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or flesh the hide, stand up.', ['stand_up()']), ('Do not grab the big red block or flesh the hide, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_flesh():
    assert _plan('Stop fleshing the hide.') == ['stop()']


def test_flesh_review_controls():
    assert _plan('Do not only flesh the hide, wave hello.') == []
    assert _plan('Do not ever again flesh the hide, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now fleshed.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just fleshed.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot fleshes the hide, wave hello.') == []
    assert _plan('The robot must flesh the hide, wave hello.') == []
    assert _plan('Grab that freshly fleshed red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or flesh the wall.', []), ('Do not merely flesh the wall, wave hello.', []), ('Do not simply flesh the wall, wave hello.', []), ('Do not grab or flesh the wall, wave hello.', ['wave()']), ('Do not grab the big red block or flesh the wall, wave hello.', ['wave()']), ('The robots flesh seams, wave hello.', []), ('The big robots flesh seams, wave hello.', []), ('The robots quickly flesh seams, wave hello.', []), ('Do not just flesh the seam, wave hello.', ['wave()']), ('Do not now flesh the seam, wave hello.', ['wave()']), ('Grab the red block near the glass flesh bin.', ['walk_toward(target=red_block)', 'grab()'])])
def test_flesh_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
