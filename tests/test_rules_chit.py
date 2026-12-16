"""Chit instruction must not plan the rest and report success.

No whitelist skill can chit, so planning the rest of the instruction
would seal a successful episode for chitting that never happened. The
planner must return no plan instead, while negated ("do not chit",
"without chitting", coordinated "do not grab or chit"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old chit bin", "my red chit bin", "the freshly chitted red block") --
and passive descriptions ("the red block that was chitted", "was just
chitted", "that got chitted", "that is getting chitted") plan exactly as
before, and stop still wins. "Do not only chit ..." stays an
instruction; "do not ever again chit ..." does not. The noun
exemption never covers a subject verb phrase ("The robot chits
the potatoes", "The robot must chit the potatoes"), while the demonstrative form
"Grab that freshly chitted red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Chit the potatoes and wave hello.', 'Chitting the potatoes, grab the red block.', 'Grab the red block, then chit the potatoes.', 'He chits the potatoes, wave hello.', 'Never wave, chit the potatoes and grab the red block.', 'Chit the potatoes, then stand up.'])
def test_chit_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not chit the potatoes, wave hello.', ['wave()']), ('Without chitting the potatoes, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never chit the potatoes, wave hello.', ['wave()']), ('Do not ever chit the potatoes, wave hello.', ['wave()']), ('Cannot chit the potatoes, wave hello.', ['wave()']), ("Shouldn't chit the potatoes, wave hello.", ['wave()']), ('Do not quickly chit the potatoes, wave hello.', ['wave()']), ('Grab the red block near the chit bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red chit bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly chitted red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old chit bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red chit bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was chitted.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly chitted.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got chitted.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets chitted every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting chitted.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or chit the potatoes, stand up.', ['stand_up()']), ('Do not grab the big red block or chit the potatoes, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_chit():
    assert _plan('Stop chitting the potatoes.') == ['stop()']


def test_chit_review_controls():
    assert _plan('Do not only chit the potatoes, wave hello.') == []
    assert _plan('Do not ever again chit the potatoes, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now chitted.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just chitted.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot chits the potatoes, wave hello.') == []
    assert _plan('The robot must chit the potatoes, wave hello.') == []
    assert _plan('Grab that freshly chitted red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('The robots chit seams, wave hello.', []), ('The big robots chit seams, wave hello.', []), ('The robots quickly chit seams, wave hello.', []), ('Do not just chit the seam, wave hello.', ['wave()']), ('Do not now chit the seam, wave hello.', ['wave()']), ('Grab the red block near the glass chit bin.', ['walk_toward(target=red_block)', 'grab()'])])
def test_chit_plural_subject_and_just_negation_controls(text, expected):
    assert _plan(text) == expected


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or chit the wall.', []), ('Do not merely chit the wall, wave hello.', []), ('Do not simply chit the wall, wave hello.', []), ('Do not grab or chit the wall, wave hello.', ['wave()']), ('Do not grab the big red block or chit the wall, wave hello.', ['wave()']), ('The robots chit seams, wave hello.', []), ('The big robots chit seams, wave hello.', []), ('The robots quickly chit seams, wave hello.', []), ('Do not just chit the seam, wave hello.', ['wave()']), ('Do not now chit the seam, wave hello.', ['wave()']), ('Grab the red block near the glass chit bin.', ['walk_toward(target=red_block)', 'grab()'])])
def test_chit_clause_boundary_and_merely_controls(text, expected):
    assert _plan(text) == expected
