"""Gesso instruction must not plan the rest and report success.

No whitelist skill can gesso, so planning the rest of the instruction
would seal a successful episode for gessoing that never happened. The
planner must return no plan instead, while negated ("do not gesso",
"without gessoing", coordinated "do not grab or gesso"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old gesso bin", "my red gesso bin", "the freshly gessoed red block") --
and passive descriptions ("the red block that was gessoed", "was just
gessoed", "that got gessoed", "that is getting gessoed") plan exactly as
before, and stop still wins. "Do not only gesso ..." stays an
instruction; "do not ever again gesso ..." does not. The noun
exemption never covers a subject verb phrase ("The robot gessoes
the panel", "The robot must gesso the panel"), while the demonstrative form
"Grab that freshly gessoed red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Gesso the panel and wave hello.', 'Gessoing the panel, grab the red block.', 'Grab the red block, then gesso the panel.', 'He gessoes the panel, wave hello.', 'Never wave, gesso the panel and grab the red block.', 'Gesso the panel, then stand up.'])
def test_gesso_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not gesso the panel, wave hello.', ['wave()']), ('Without gessoing the panel, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never gesso the panel, wave hello.', ['wave()']), ('Do not ever gesso the panel, wave hello.', ['wave()']), ('Cannot gesso the panel, wave hello.', ['wave()']), ("Shouldn't gesso the panel, wave hello.", ['wave()']), ('Do not quickly gesso the panel, wave hello.', ['wave()']), ('Grab the red block near the gesso bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red gesso bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly gessoed red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old gesso bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red gesso bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was gessoed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly gessoed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got gessoed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets gessoed every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting gessoed.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or gesso the panel, stand up.', ['stand_up()']), ('Do not grab the big red block or gesso the panel, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_gesso():
    assert _plan('Stop gessoing the panel.') == ['stop()']


def test_gesso_review_controls():
    assert _plan('Do not only gesso the panel, wave hello.') == []
    assert _plan('Do not ever again gesso the panel, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now gessoed.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just gessoed.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot gessoes the panel, wave hello.') == []
    assert _plan('The robot must gesso the panel, wave hello.') == []
    assert _plan('Grab that freshly gessoed red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or gesso the wall.', []), ('Do not merely gesso the wall, wave hello.', []), ('Do not simply gesso the wall, wave hello.', []), ('Do not grab or gesso the wall, wave hello.', ['wave()']), ('Do not grab the big red block or gesso the wall, wave hello.', ['wave()']), ('The robots gesso seams, wave hello.', []), ('The big robots gesso seams, wave hello.', []), ('The robots quickly gesso seams, wave hello.', []), ('Do not just gesso the seam, wave hello.', ['wave()']), ('Do not now gesso the seam, wave hello.', ['wave()']), ('Grab the red block near the glass gesso bin.', ['walk_toward(target=red_block)', 'grab()'])])
def test_gesso_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
