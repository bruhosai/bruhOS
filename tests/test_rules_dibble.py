"""Dibble instruction must not plan the rest and report success.

No whitelist skill can dibble, so planning the rest of the instruction
would seal a successful episode for dibbling that never happened. The
planner must return no plan instead, while negated ("do not dibble",
"without dibbling", coordinated "do not grab or dibble"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old dibble bin", "my red dibble bin", "the freshly dibbled red block") --
and passive descriptions ("the red block that was dibbled", "was just
dibbled", "that got dibbled", "that is getting dibbled") plan exactly as
before, and stop still wins. "Do not only dibble ..." stays an
instruction; "do not ever again dibble ..." does not. The noun
exemption never covers a subject verb phrase ("The robot dibbles
the bed", "The robot must dibble the bed"), while the demonstrative form
"Grab that freshly dibbled red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Dibble the bed and wave hello.', 'Dibbling the bed, grab the red block.', 'Grab the red block, then dibble the bed.', 'He dibbles the bed, wave hello.', 'Never wave, dibble the bed and grab the red block.', 'Dibble the bed, then stand up.'])
def test_dibble_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not dibble the bed, wave hello.', ['wave()']), ('Without dibbling the bed, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never dibble the bed, wave hello.', ['wave()']), ('Do not ever dibble the bed, wave hello.', ['wave()']), ('Cannot dibble the bed, wave hello.', ['wave()']), ("Shouldn't dibble the bed, wave hello.", ['wave()']), ('Do not quickly dibble the bed, wave hello.', ['wave()']), ('Grab the red block near the dibble bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red dibble bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly dibbled red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old dibble bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red dibble bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was dibbled.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly dibbled.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got dibbled.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets dibbled every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting dibbled.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or dibble the bed, stand up.', ['stand_up()']), ('Do not grab the big red block or dibble the bed, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_dibble():
    assert _plan('Stop dibbling the bed.') == ['stop()']


def test_dibble_review_controls():
    assert _plan('Do not only dibble the bed, wave hello.') == []
    assert _plan('Do not ever again dibble the bed, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now dibbled.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just dibbled.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot dibbles the bed, wave hello.') == []
    assert _plan('The robot must dibble the bed, wave hello.') == []
    assert _plan('Grab that freshly dibbled red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('The robots dibble seams, wave hello.', []), ('The big robots dibble seams, wave hello.', []), ('The robots quickly dibble seams, wave hello.', []), ('Do not just dibble the seam, wave hello.', ['wave()']), ('Do not now dibble the seam, wave hello.', ['wave()']), ('Grab the red block near the glass dibble bin.', ['walk_toward(target=red_block)', 'grab()'])])
def test_dibble_plural_subject_and_just_negation_controls(text, expected):
    assert _plan(text) == expected


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or dibble the wall.', []), ('Do not merely dibble the wall, wave hello.', []), ('Do not simply dibble the wall, wave hello.', []), ('Do not grab or dibble the wall, wave hello.', ['wave()']), ('Do not grab the big red block or dibble the wall, wave hello.', ['wave()']), ('The robots dibble seams, wave hello.', []), ('The big robots dibble seams, wave hello.', []), ('The robots quickly dibble seams, wave hello.', []), ('Do not just dibble the seam, wave hello.', ['wave()']), ('Do not now dibble the seam, wave hello.', ['wave()']), ('Grab the red block near the glass dibble bin.', ['walk_toward(target=red_block)', 'grab()'])])
def test_dibble_clause_boundary_and_merely_controls(text, expected):
    assert _plan(text) == expected
