"""Thermoform instruction must not plan the rest and report success.

No whitelist skill can thermoform, so planning the rest of the instruction
would seal a successful episode for thermoforming that never happened. The
planner must return no plan instead, while negated ("do not thermoform",
"without thermoforming", coordinated "do not grab or thermoform"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old thermoform bin", "my red thermoform bin", "the freshly thermoformed red block") --
and passive descriptions ("the red block that was thermoformed", "was just
thermoformed", "that got thermoformed", "that is getting thermoformed") plan exactly as
before, and stop still wins. "Do not only thermoform ..." stays an
instruction; "do not ever again thermoform ..." does not. The noun
exemption never covers a subject verb phrase ("The robot thermoforms
the sheet", "The robot must thermoform the sheet"), while the demonstrative form
"Grab that freshly thermoformed red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Thermoform the sheet and wave hello.', 'Thermoforming the sheet, grab the red block.', 'Grab the red block, then thermoform the sheet.', 'He thermoforms the sheet, wave hello.', 'Never wave, thermoform the sheet and grab the red block.', 'Thermoform the sheet, then stand up.'])
def test_thermoform_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not thermoform the sheet, wave hello.', ['wave()']), ('Without thermoforming the sheet, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never thermoform the sheet, wave hello.', ['wave()']), ('Do not ever thermoform the sheet, wave hello.', ['wave()']), ('Cannot thermoform the sheet, wave hello.', ['wave()']), ("Shouldn't thermoform the sheet, wave hello.", ['wave()']), ('Do not quickly thermoform the sheet, wave hello.', ['wave()']), ('Grab the red block near the thermoform bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red thermoform bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly thermoformed red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old thermoform bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red thermoform bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was thermoformed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly thermoformed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got thermoformed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets thermoformed every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting thermoformed.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or thermoform the sheet, stand up.', ['stand_up()']), ('Do not grab the big red block or thermoform the sheet, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_thermoform():
    assert _plan('Stop thermoforming the sheet.') == ['stop()']


def test_thermoform_review_controls():
    assert _plan('Do not only thermoform the sheet, wave hello.') == []
    assert _plan('Do not ever again thermoform the sheet, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now thermoformed.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just thermoformed.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot thermoforms the sheet, wave hello.') == []
    assert _plan('The robot must thermoform the sheet, wave hello.') == []
    assert _plan('Grab that freshly thermoformed red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or thermoform the wall.', []), ('Do not merely thermoform the wall, wave hello.', []), ('Do not simply thermoform the wall, wave hello.', []), ('Do not grab or thermoform the wall, wave hello.', ['wave()']), ('Do not grab the big red block or thermoform the wall, wave hello.', ['wave()']), ('The robots thermoform seams, wave hello.', []), ('The big robots thermoform seams, wave hello.', []), ('The robots quickly thermoform seams, wave hello.', []), ('Do not just thermoform the seam, wave hello.', ['wave()']), ('Do not now thermoform the seam, wave hello.', ['wave()']), ('Grab the red block near the glass thermoform bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children thermoform hides, wave hello.', []), ('The robots do thermoform hides, wave hello.', []), ('Do not grab the block, wave or thermoform the wall, stand up.', [])])
def test_thermoform_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
