"""Scud instruction must not plan the rest and report success.

No whitelist skill can scud, so planning the rest of the instruction
would seal a successful episode for scudding that never happened. The
planner must return no plan instead, while negated ("do not scud",
"without scudding", coordinated "do not grab or scud"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old scud bin", "my red scud bin", "the freshly scudded red block") --
and passive descriptions ("the red block that was scudded", "was just
scudded", "that got scudded", "that is getting scudded") plan exactly as
before, and stop still wins. "Do not only scud ..." stays an
instruction; "do not ever again scud ..." does not. The noun
exemption never covers a subject verb phrase ("The robot scuds
the hide", "The robot must scud the hide"), while the demonstrative form
"Grab that freshly scudded red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Scud the hide and wave hello.', 'Scudding the hide, grab the red block.', 'Grab the red block, then scud the hide.', 'He scuds the hide, wave hello.', 'Never wave, scud the hide and grab the red block.', 'Scud the hide, then stand up.'])
def test_scud_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not scud the hide, wave hello.', ['wave()']), ('Without scudding the hide, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never scud the hide, wave hello.', ['wave()']), ('Do not ever scud the hide, wave hello.', ['wave()']), ('Cannot scud the hide, wave hello.', ['wave()']), ("Shouldn't scud the hide, wave hello.", ['wave()']), ('Do not quickly scud the hide, wave hello.', ['wave()']), ('Grab the red block near the scud bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red scud bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly scudded red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old scud bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red scud bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was scudded.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly scudded.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got scudded.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets scudded every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting scudded.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or scud the hide, stand up.', ['stand_up()']), ('Do not grab the big red block or scud the hide, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_scud():
    assert _plan('Stop scudding the hide.') == ['stop()']


def test_scud_review_controls():
    assert _plan('Do not only scud the hide, wave hello.') == []
    assert _plan('Do not ever again scud the hide, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now scudded.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just scudded.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot scuds the hide, wave hello.') == []
    assert _plan('The robot must scud the hide, wave hello.') == []
    assert _plan('Grab that freshly scudded red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or scud the wall.', []), ('Do not merely scud the wall, wave hello.', []), ('Do not simply scud the wall, wave hello.', []), ('Do not grab or scud the wall, wave hello.', ['wave()']), ('Do not grab the big red block or scud the wall, wave hello.', ['wave()']), ('The robots scud seams, wave hello.', []), ('The big robots scud seams, wave hello.', []), ('The robots quickly scud seams, wave hello.', []), ('Do not just scud the seam, wave hello.', ['wave()']), ('Do not now scud the seam, wave hello.', ['wave()']), ('Grab the red block near the glass scud bin.', ['walk_toward(target=red_block)', 'grab()'])])
def test_scud_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
