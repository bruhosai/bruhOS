"""Leaven instruction must not plan the rest and report success.

No whitelist skill can leaven, so planning the rest of the instruction
would seal a successful episode for leavening that never happened. The
planner must return no plan instead, while negated ("do not leaven",
"without leavening", coordinated "do not grab or leaven"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old leaven bin", "my red leaven bin", "the freshly leavened red block") --
and passive descriptions ("the red block that was leavened", "was just
leavened", "that got leavened", "that is getting leavened") plan exactly as
before, and stop still wins. "Do not only leaven ..." stays an
instruction; "do not ever again leaven ..." does not. The noun
exemption never covers a subject verb phrase ("The robot leavens
the dough", "The robot must leaven the dough"), while the demonstrative form
"Grab that freshly leavened red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Leaven the dough and wave hello.', 'Leavening the dough, grab the red block.', 'Grab the red block, then leaven the dough.', 'He leavens the dough, wave hello.', 'Never wave, leaven the dough and grab the red block.', 'Leaven the dough, then stand up.'])
def test_leaven_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not leaven the dough, wave hello.', ['wave()']), ('Without leavening the dough, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never leaven the dough, wave hello.', ['wave()']), ('Do not ever leaven the dough, wave hello.', ['wave()']), ('Cannot leaven the dough, wave hello.', ['wave()']), ("Shouldn't leaven the dough, wave hello.", ['wave()']), ('Do not quickly leaven the dough, wave hello.', ['wave()']), ('Grab the red block near the leaven bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red leaven bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly leavened red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old leaven bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red leaven bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was leavened.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly leavened.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got leavened.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets leavened every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting leavened.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or leaven the dough, stand up.', ['stand_up()']), ('Do not grab the big red block or leaven the dough, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_leaven():
    assert _plan('Stop leavening the dough.') == ['stop()']


def test_leaven_review_controls():
    assert _plan('Do not only leaven the dough, wave hello.') == []
    assert _plan('Do not ever again leaven the dough, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now leavened.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just leavened.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot leavens the dough, wave hello.') == []
    assert _plan('The robot must leaven the dough, wave hello.') == []
    assert _plan('Grab that freshly leavened red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or leaven the wall.', []), ('Do not merely leaven the wall, wave hello.', []), ('Do not simply leaven the wall, wave hello.', []), ('Do not grab or leaven the wall, wave hello.', ['wave()']), ('Do not grab the big red block or leaven the wall, wave hello.', ['wave()']), ('The robots leaven seams, wave hello.', []), ('The big robots leaven seams, wave hello.', []), ('The robots quickly leaven seams, wave hello.', []), ('Do not just leaven the seam, wave hello.', ['wave()']), ('Do not now leaven the seam, wave hello.', ['wave()']), ('Grab the red block near the glass leaven bin.', ['walk_toward(target=red_block)', 'grab()'])])
def test_leaven_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected


@pytest.mark.parametrize("text,expected", [('The children leaven oysters, wave hello.', []), ('The people leaven seams, wave hello.', []), ('Do not grab the block, wave or leaven the wall, stand up.', []), ('Grab the red block near the red shiny new bright big round small old heavy leaven bin.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab the big red block or leaven the wall, wave hello.', ['wave()']), ('Do not wave or leaven the wall, stand up.', ['stand_up()'])])
def test_leaven_irregular_plural_comma_clause_modifier_cap(text, expected):
    assert _plan(text) == expected
