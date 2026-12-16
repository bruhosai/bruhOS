"""Vitrify instruction must not plan the rest and report success.

No whitelist skill can vitrify, so planning the rest of the instruction
would seal a successful episode for vitrifying that never happened. The
planner must return no plan instead, while negated ("do not vitrify",
"without vitrifying", coordinated "do not grab or vitrify"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old vitrify bin", "my red vitrify bin", "the freshly vitrified red block") --
and passive descriptions ("the red block that was vitrified", "was just
vitrified", "that got vitrified", "that is getting vitrified") plan exactly as
before, and stop still wins. "Do not only vitrify ..." stays an
instruction; "do not ever again vitrify ..." does not. The noun
exemption never covers a subject verb phrase ("The robot vitrifies
the clay", "The robot must vitrify the clay"), while the demonstrative form
"Grab that freshly vitrified red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Vitrify the clay and wave hello.', 'Vitrifying the clay, grab the red block.', 'Grab the red block, then vitrify the clay.', 'He vitrifies the clay, wave hello.', 'Never wave, vitrify the clay and grab the red block.', 'Vitrify the clay, then stand up.'])
def test_vitrify_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not vitrify the clay, wave hello.', ['wave()']), ('Without vitrifying the clay, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never vitrify the clay, wave hello.', ['wave()']), ('Do not ever vitrify the clay, wave hello.', ['wave()']), ('Cannot vitrify the clay, wave hello.', ['wave()']), ("Shouldn't vitrify the clay, wave hello.", ['wave()']), ('Do not quickly vitrify the clay, wave hello.', ['wave()']), ('Grab the red block near the vitrify bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red vitrify bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly vitrified red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old vitrify bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red vitrify bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was vitrified.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly vitrified.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got vitrified.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets vitrified every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting vitrified.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or vitrify the clay, stand up.', ['stand_up()']), ('Do not grab the big red block or vitrify the clay, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_vitrify():
    assert _plan('Stop vitrifying the clay.') == ['stop()']


def test_vitrify_review_controls():
    assert _plan('Do not only vitrify the clay, wave hello.') == []
    assert _plan('Do not ever again vitrify the clay, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now vitrified.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just vitrified.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot vitrifies the clay, wave hello.') == []
    assert _plan('The robot must vitrify the clay, wave hello.') == []
    assert _plan('Grab that freshly vitrified red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or vitrify the wall.', []), ('Do not merely vitrify the wall, wave hello.', []), ('Do not simply vitrify the wall, wave hello.', []), ('Do not grab or vitrify the wall, wave hello.', ['wave()']), ('Do not grab the big red block or vitrify the wall, wave hello.', ['wave()']), ('The robots vitrify seams, wave hello.', []), ('The big robots vitrify seams, wave hello.', []), ('The robots quickly vitrify seams, wave hello.', []), ('Do not just vitrify the seam, wave hello.', ['wave()']), ('Do not now vitrify the seam, wave hello.', ['wave()']), ('Grab the red block near the glass vitrify bin.', ['walk_toward(target=red_block)', 'grab()'])])
def test_vitrify_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
