"""Dehorn instruction must not plan the rest and report success.

No whitelist skill can dehorn, so planning the rest of the instruction
would seal a successful episode for dehorning that never happened. The
planner must return no plan instead, while negated ("do not dehorn",
"without dehorning", coordinated "do not grab or dehorn"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old dehorn bin", "my red dehorn bin", "the freshly dehorned red block") --
and passive descriptions ("the red block that was dehorned", "was just
dehorned", "that got dehorned", "that is getting dehorned") plan exactly as
before, and stop still wins. "Do not only dehorn ..." stays an
instruction; "do not ever again dehorn ..." does not. The noun
exemption never covers a subject verb phrase ("The robot dehorns
the goat", "The robot must dehorn the goat"), while the demonstrative form
"Grab that freshly dehorned red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Dehorn the goat and wave hello.', 'Dehorning the goat, grab the red block.', 'Grab the red block, then dehorn the goat.', 'He dehorns the goat, wave hello.', 'Never wave, dehorn the goat and grab the red block.', 'Dehorn the goat, then stand up.'])
def test_dehorn_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not dehorn the goat, wave hello.', ['wave()']), ('Without dehorning the goat, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never dehorn the goat, wave hello.', ['wave()']), ('Do not ever dehorn the goat, wave hello.', ['wave()']), ('Cannot dehorn the goat, wave hello.', ['wave()']), ("Shouldn't dehorn the goat, wave hello.", ['wave()']), ('Do not quickly dehorn the goat, wave hello.', ['wave()']), ('Grab the red block near the dehorn bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red dehorn bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly dehorned red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old dehorn bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red dehorn bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was dehorned.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly dehorned.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got dehorned.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets dehorned every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting dehorned.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or dehorn the goat, stand up.', ['stand_up()']), ('Do not grab the big red block or dehorn the goat, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_dehorn():
    assert _plan('Stop dehorning the goat.') == ['stop()']


def test_dehorn_review_controls():
    assert _plan('Do not only dehorn the goat, wave hello.') == []
    assert _plan('Do not ever again dehorn the goat, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now dehorned.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just dehorned.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot dehorns the goat, wave hello.') == []
    assert _plan('The robot must dehorn the goat, wave hello.') == []
    assert _plan('Grab that freshly dehorned red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or dehorn the wall.', []), ('Do not merely dehorn the wall, wave hello.', []), ('Do not simply dehorn the wall, wave hello.', []), ('Do not grab or dehorn the wall, wave hello.', ['wave()']), ('Do not grab the big red block or dehorn the wall, wave hello.', ['wave()']), ('The robots dehorn seams, wave hello.', []), ('The big robots dehorn seams, wave hello.', []), ('The robots quickly dehorn seams, wave hello.', []), ('Do not just dehorn the seam, wave hello.', ['wave()']), ('Do not now dehorn the seam, wave hello.', ['wave()']), ('Grab the red block near the glass dehorn bin.', ['walk_toward(target=red_block)', 'grab()'])])
def test_dehorn_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected


@pytest.mark.parametrize("text,expected", [('The children dehorn oysters, wave hello.', []), ('The people dehorn seams, wave hello.', []), ('Do not grab the block, wave or dehorn the wall, stand up.', []), ('Grab the red block near the red shiny new bright big round small old heavy dehorn bin.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab the big red block or dehorn the wall, wave hello.', ['wave()']), ('Do not wave or dehorn the wall, stand up.', ['stand_up()'])])
def test_dehorn_irregular_plural_comma_clause_modifier_cap(text, expected):
    assert _plan(text) == expected
