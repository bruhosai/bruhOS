"""Glean instruction must not plan the rest and report success.

No whitelist skill can glean, so planning the rest of the instruction
would seal a successful episode for gleaning that never happened. The
planner must return no plan instead, while negated ("do not glean",
"without gleaning", coordinated "do not grab or glean"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old glean bin", "my red glean bin", "the freshly gleaned red block") --
and passive descriptions ("the red block that was gleaned", "was just
gleaned", "that got gleaned", "that is getting gleaned") plan exactly as
before, and stop still wins. "Do not only glean ..." stays an
instruction; "do not ever again glean ..." does not. The noun
exemption never covers a subject verb phrase ("The robot gleans
the field", "The robot must glean the field"), while the demonstrative form
"Grab that freshly gleaned red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Glean the field and wave hello.', 'Gleaning the field, grab the red block.', 'Grab the red block, then glean the field.', 'He gleans the field, wave hello.', 'Never wave, glean the field and grab the red block.', 'Glean the field, then stand up.'])
def test_glean_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not glean the field, wave hello.', ['wave()']), ('Without gleaning the field, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never glean the field, wave hello.', ['wave()']), ('Do not ever glean the field, wave hello.', ['wave()']), ('Cannot glean the field, wave hello.', ['wave()']), ("Shouldn't glean the field, wave hello.", ['wave()']), ('Do not quickly glean the field, wave hello.', ['wave()']), ('Grab the red block near the glean bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red glean bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly gleaned red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old glean bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red glean bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was gleaned.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly gleaned.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got gleaned.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets gleaned every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting gleaned.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or glean the field, stand up.', ['stand_up()']), ('Do not grab the big red block or glean the field, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_glean():
    assert _plan('Stop gleaning the field.') == ['stop()']


def test_glean_review_controls():
    assert _plan('Do not only glean the field, wave hello.') == []
    assert _plan('Do not ever again glean the field, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now gleaned.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just gleaned.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot gleans the field, wave hello.') == []
    assert _plan('The robot must glean the field, wave hello.') == []
    assert _plan('Grab that freshly gleaned red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or glean the wall.', []), ('Do not merely glean the wall, wave hello.', []), ('Do not simply glean the wall, wave hello.', []), ('Do not grab or glean the wall, wave hello.', ['wave()']), ('Do not grab the big red block or glean the wall, wave hello.', ['wave()']), ('The robots glean seams, wave hello.', []), ('The big robots glean seams, wave hello.', []), ('The robots quickly glean seams, wave hello.', []), ('Do not just glean the seam, wave hello.', ['wave()']), ('Do not now glean the seam, wave hello.', ['wave()']), ('Grab the red block near the glass glean bin.', ['walk_toward(target=red_block)', 'grab()'])])
def test_glean_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected


@pytest.mark.parametrize("text,expected", [('The children glean oysters, wave hello.', []), ('The people glean seams, wave hello.', []), ('Do not grab the block, wave or glean the wall, stand up.', []), ('Grab the red block near the red shiny new bright big round small old heavy glean bin.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab the big red block or glean the wall, wave hello.', ['wave()']), ('Do not wave or glean the wall, stand up.', ['stand_up()'])])
def test_glean_irregular_plural_comma_clause_modifier_cap(text, expected):
    assert _plan(text) == expected
