"""Calcine instruction must not plan the rest and report success.

No whitelist skill can calcine, so planning the rest of the instruction
would seal a successful episode for calcining that never happened. The
planner must return no plan instead, while negated ("do not calcine",
"without calcining", coordinated "do not grab or calcine"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old calcine bin", "my red calcine bin", "the freshly calcined red block") --
and passive descriptions ("the red block that was calcined", "was just
calcined", "that got calcined", "that is getting calcined") plan exactly as
before, and stop still wins. "Do not only calcine ..." stays an
instruction; "do not ever again calcine ..." does not. The noun
exemption never covers a subject verb phrase ("The robot calcines
the limestone", "The robot must calcine the limestone"), while the demonstrative form
"Grab that freshly calcined red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Calcine the limestone and wave hello.', 'Calcining the limestone, grab the red block.', 'Grab the red block, then calcine the limestone.', 'He calcines the limestone, wave hello.', 'Never wave, calcine the limestone and grab the red block.', 'Calcine the limestone, then stand up.'])
def test_calcine_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not calcine the limestone, wave hello.', ['wave()']), ('Without calcining the limestone, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never calcine the limestone, wave hello.', ['wave()']), ('Do not ever calcine the limestone, wave hello.', ['wave()']), ('Cannot calcine the limestone, wave hello.', ['wave()']), ("Shouldn't calcine the limestone, wave hello.", ['wave()']), ('Do not quickly calcine the limestone, wave hello.', ['wave()']), ('Grab the red block near the calcine bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red calcine bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly calcined red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old calcine bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red calcine bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was calcined.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly calcined.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got calcined.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets calcined every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting calcined.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or calcine the limestone, stand up.', ['stand_up()']), ('Do not grab the big red block or calcine the limestone, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_calcine():
    assert _plan('Stop calcining the limestone.') == ['stop()']


def test_calcine_review_controls():
    assert _plan('Do not only calcine the limestone, wave hello.') == []
    assert _plan('Do not ever again calcine the limestone, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now calcined.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just calcined.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot calcines the limestone, wave hello.') == []
    assert _plan('The robot must calcine the limestone, wave hello.') == []
    assert _plan('Grab that freshly calcined red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or calcine the wall.', []), ('Do not merely calcine the wall, wave hello.', []), ('Do not simply calcine the wall, wave hello.', []), ('Do not solely calcine the wall, wave hello.', []), ('Do not grab or calcine the wall, wave hello.', ['wave()']), ('Do not grab the big red block or calcine the wall, wave hello.', ['wave()']), ('The robots calcine seams, wave hello.', []), ('The big robots calcine seams, wave hello.', []), ('The robots quickly calcine seams, wave hello.', []), ('Do not just calcine the seam, wave hello.', ['wave()']), ('Do not now calcine the seam, wave hello.', ['wave()']), ('Grab the red block near the glass calcine bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children calcine hides, wave hello.', []), ('The robots do calcine hides, wave hello.', []), ('Do not grab the block, wave or calcine the wall, stand up.', [])])
def test_calcine_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
