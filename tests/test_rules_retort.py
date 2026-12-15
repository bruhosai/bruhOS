"""Retort instruction must not plan the rest and report success.

No whitelist skill can retort, so planning the rest of the instruction
would seal a successful episode for retorting that never happened. The
planner must return no plan instead, while negated ("do not retort",
"without retorting", coordinated "do not grab or retort"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old retort bin", "my red retort bin", "the freshly retorted red block") --
and passive descriptions ("the red block that was retorted", "was just
retorted", "that got retorted", "that is getting retorted") plan exactly as
before, and stop still wins. "Do not only retort ..." stays an
instruction; "do not ever again retort ..." does not. The noun
exemption never covers a subject verb phrase ("The robot retorts
the ore", "The robot must retort the ore"), while the demonstrative form
"Grab that freshly retorted red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Retort the ore and wave hello.', 'Retorting the ore, grab the red block.', 'Grab the red block, then retort the ore.', 'He retorts the ore, wave hello.', 'Never wave, retort the ore and grab the red block.', 'Retort the ore, then stand up.'])
def test_retort_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not retort the ore, wave hello.', ['wave()']), ('Without retorting the ore, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never retort the ore, wave hello.', ['wave()']), ('Do not ever retort the ore, wave hello.', ['wave()']), ('Cannot retort the ore, wave hello.', ['wave()']), ("Shouldn't retort the ore, wave hello.", ['wave()']), ('Do not quickly retort the ore, wave hello.', ['wave()']), ('Grab the red block near the retort bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red retort bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly retorted red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old retort bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red retort bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was retorted.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly retorted.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got retorted.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets retorted every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting retorted.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or retort the ore, stand up.', ['stand_up()']), ('Do not grab the big red block or retort the ore, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_retort():
    assert _plan('Stop retorting the ore.') == ['stop()']


def test_retort_review_controls():
    assert _plan('Do not only retort the ore, wave hello.') == []
    assert _plan('Do not ever again retort the ore, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now retorted.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just retorted.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot retorts the ore, wave hello.') == []
    assert _plan('The robot must retort the ore, wave hello.') == []
    assert _plan('Grab that freshly retorted red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or retort the wall.', []), ('Do not merely retort the wall, wave hello.', []), ('Do not simply retort the wall, wave hello.', []), ('Do not grab or retort the wall, wave hello.', ['wave()']), ('Do not grab the big red block or retort the wall, wave hello.', ['wave()']), ('The robots retort seams, wave hello.', []), ('The big robots retort seams, wave hello.', []), ('The robots quickly retort seams, wave hello.', []), ('Do not just retort the seam, wave hello.', ['wave()']), ('Do not now retort the seam, wave hello.', ['wave()']), ('Grab the red block near the glass retort bin.', ['walk_toward(target=red_block)', 'grab()'])])
def test_retort_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
