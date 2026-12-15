"""Tenon instruction must not plan the rest and report success.

No whitelist skill can tenon, so planning the rest of the instruction
would seal a successful episode for tenoning that never happened. The
planner must return no plan instead, while negated ("do not tenon",
"without tenoning", coordinated "do not grab or tenon"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old tenon bin", "my red tenon bin", "the freshly tenoned red block") --
and passive descriptions ("the red block that was tenoned", "was just
tenoned", "that got tenoned", "that is getting tenoned") plan exactly as
before, and stop still wins. "Do not only tenon ..." stays an
instruction; "do not ever again tenon ..." does not. The noun
exemption never covers a subject verb phrase ("The robot tenons
the rail", "The robot must tenon the rail"), while the demonstrative form
"Grab that freshly tenoned red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Tenon the rail and wave hello.', 'Tenoning the rail, grab the red block.', 'Grab the red block, then tenon the rail.', 'He tenons the rail, wave hello.', 'Never wave, tenon the rail and grab the red block.', 'Tenon the rail, then stand up.'])
def test_tenon_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not tenon the rail, wave hello.', ['wave()']), ('Without tenoning the rail, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never tenon the rail, wave hello.', ['wave()']), ('Do not ever tenon the rail, wave hello.', ['wave()']), ('Cannot tenon the rail, wave hello.', ['wave()']), ("Shouldn't tenon the rail, wave hello.", ['wave()']), ('Do not quickly tenon the rail, wave hello.', ['wave()']), ('Grab the red block near the tenon bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red tenon bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly tenoned red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old tenon bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red tenon bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was tenoned.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly tenoned.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got tenoned.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets tenoned every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting tenoned.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or tenon the rail, stand up.', ['stand_up()']), ('Do not grab the big red block or tenon the rail, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_tenon():
    assert _plan('Stop tenoning the rail.') == ['stop()']


def test_tenon_review_controls():
    assert _plan('Do not only tenon the rail, wave hello.') == []
    assert _plan('Do not ever again tenon the rail, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now tenoned.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just tenoned.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot tenons the rail, wave hello.') == []
    assert _plan('The robot must tenon the rail, wave hello.') == []
    assert _plan('Grab that freshly tenoned red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or tenon the wall.', []), ('Do not merely tenon the wall, wave hello.', []), ('Do not simply tenon the wall, wave hello.', []), ('Do not grab or tenon the wall, wave hello.', ['wave()']), ('Do not grab the big red block or tenon the wall, wave hello.', ['wave()']), ('The robots tenon seams, wave hello.', []), ('The big robots tenon seams, wave hello.', []), ('The robots quickly tenon seams, wave hello.', []), ('Do not just tenon the seam, wave hello.', ['wave()']), ('Do not now tenon the seam, wave hello.', ['wave()']), ('Grab the red block near the glass tenon bin.', ['walk_toward(target=red_block)', 'grab()'])])
def test_tenon_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
