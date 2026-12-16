"""Truss instruction must not plan the rest and report success.

No whitelist skill can truss, so planning the rest of the instruction
would seal a successful episode for trussing that never happened. The
planner must return no plan instead, while negated ("do not truss",
"without trussing", coordinated "do not grab or truss"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old truss bin", "my red truss bin", "the freshly trussed red block") --
and passive descriptions ("the red block that was trussed", "was just
trussed", "that got trussed", "that is getting trussed") plan exactly as
before, and stop still wins. "Do not only truss ..." stays an
instruction; "do not ever again truss ..." does not. The noun
exemption never covers a subject verb phrase ("The robot trusses
the chicken", "The robot must truss the chicken"), while the demonstrative form
"Grab that freshly trussed red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Truss the chicken and wave hello.', 'Trussing the chicken, grab the red block.', 'Grab the red block, then truss the chicken.', 'He trusses the chicken, wave hello.', 'Never wave, truss the chicken and grab the red block.', 'Truss the chicken, then stand up.'])
def test_truss_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not truss the chicken, wave hello.', ['wave()']), ('Without trussing the chicken, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never truss the chicken, wave hello.', ['wave()']), ('Do not ever truss the chicken, wave hello.', ['wave()']), ('Cannot truss the chicken, wave hello.', ['wave()']), ("Shouldn't truss the chicken, wave hello.", ['wave()']), ('Do not quickly truss the chicken, wave hello.', ['wave()']), ('Grab the red block near the truss bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red truss bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly trussed red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old truss bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red truss bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was trussed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly trussed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got trussed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets trussed every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting trussed.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or truss the chicken, stand up.', ['stand_up()']), ('Do not grab the big red block or truss the chicken, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_truss():
    assert _plan('Stop trussing the chicken.') == ['stop()']


def test_truss_review_controls():
    assert _plan('Do not only truss the chicken, wave hello.') == []
    assert _plan('Do not ever again truss the chicken, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now trussed.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just trussed.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot trusses the chicken, wave hello.') == []
    assert _plan('The robot must truss the chicken, wave hello.') == []
    assert _plan('Grab that freshly trussed red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or truss the wall.', []), ('Do not merely truss the wall, wave hello.', []), ('Do not simply truss the wall, wave hello.', []), ('Do not grab or truss the wall, wave hello.', ['wave()']), ('Do not grab the big red block or truss the wall, wave hello.', ['wave()']), ('The robots truss seams, wave hello.', []), ('The big robots truss seams, wave hello.', []), ('The robots quickly truss seams, wave hello.', []), ('Do not just truss the seam, wave hello.', ['wave()']), ('Do not now truss the seam, wave hello.', ['wave()']), ('Grab the red block near the glass truss bin.', ['walk_toward(target=red_block)', 'grab()'])])
def test_truss_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected


@pytest.mark.parametrize("text,expected", [('The children truss oysters, wave hello.', []), ('The people truss seams, wave hello.', []), ('Do not grab the block, wave or truss the wall, stand up.', []), ('Grab the red block near the red shiny new bright big round small old heavy truss bin.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab the big red block or truss the wall, wave hello.', ['wave()']), ('Do not wave or truss the wall, stand up.', ['stand_up()'])])
def test_truss_irregular_plural_comma_clause_modifier_cap(text, expected):
    assert _plan(text) == expected
