"""Taw instruction must not plan the rest and report success.

No whitelist skill can taw, so planning the rest of the instruction
would seal a successful episode for tawing that never happened. The
planner must return no plan instead, while negated ("do not taw",
"without tawing", coordinated "do not grab or taw"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old taw bin", "my red taw bin", "the freshly tawed red block") --
and passive descriptions ("the red block that was tawed", "was just
tawed", "that got tawed", "that is getting tawed") plan exactly as
before, and stop still wins. "Do not only taw ..." stays an
instruction; "do not ever again taw ..." does not. The noun
exemption never covers a subject verb phrase ("The robot taws
the hide", "The robot must taw the hide"), while the demonstrative form
"Grab that freshly tawed red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Taw the hide and wave hello.', 'Tawing the hide, grab the red block.', 'Grab the red block, then taw the hide.', 'He taws the hide, wave hello.', 'Never wave, taw the hide and grab the red block.', 'Taw the hide, then stand up.'])
def test_taw_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not taw the hide, wave hello.', ['wave()']), ('Without tawing the hide, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never taw the hide, wave hello.', ['wave()']), ('Do not ever taw the hide, wave hello.', ['wave()']), ('Cannot taw the hide, wave hello.', ['wave()']), ("Shouldn't taw the hide, wave hello.", ['wave()']), ('Do not quickly taw the hide, wave hello.', ['wave()']), ('Grab the red block near the taw bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red taw bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly tawed red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old taw bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red taw bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was tawed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly tawed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got tawed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets tawed every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting tawed.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or taw the hide, stand up.', ['stand_up()']), ('Do not grab the big red block or taw the hide, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_taw():
    assert _plan('Stop tawing the hide.') == ['stop()']


def test_taw_review_controls():
    assert _plan('Do not only taw the hide, wave hello.') == []
    assert _plan('Do not ever again taw the hide, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now tawed.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just tawed.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot taws the hide, wave hello.') == []
    assert _plan('The robot must taw the hide, wave hello.') == []
    assert _plan('Grab that freshly tawed red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or taw the wall.', []), ('Do not merely taw the wall, wave hello.', []), ('Do not simply taw the wall, wave hello.', []), ('Do not grab or taw the wall, wave hello.', ['wave()']), ('Do not grab the big red block or taw the wall, wave hello.', ['wave()']), ('The robots taw seams, wave hello.', []), ('The big robots taw seams, wave hello.', []), ('The robots quickly taw seams, wave hello.', []), ('Do not just taw the seam, wave hello.', ['wave()']), ('Do not now taw the seam, wave hello.', ['wave()']), ('Grab the red block near the glass taw bin.', ['walk_toward(target=red_block)', 'grab()'])])
def test_taw_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
