"""Inquartate instruction must not plan the rest and report success.

No whitelist skill can inquartate, so planning the rest of the instruction
would seal a successful episode for inquartating that never happened. The
planner must return no plan instead, while negated ("do not inquartate",
"without inquartating", coordinated "do not grab or inquartate"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old inquartate bin", "my red inquartate bin", "the freshly inquartated red block") --
and passive descriptions ("the red block that was inquartated", "was just
inquartated", "that got inquartated", "that is getting inquartated") plan exactly as
before, and stop still wins. "Do not only inquartate ..." stays an
instruction; "do not ever again inquartate ..." does not. The noun
exemption never covers a subject verb phrase ("The robot inquartates
the ore", "The robot must inquartate the ore"), while the demonstrative form
"Grab that freshly inquartated red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Inquartate the ore and wave hello.', 'Inquartating the ore, grab the red block.', 'Grab the red block, then inquartate the ore.', 'He inquartates the ore, wave hello.', 'Never wave, inquartate the ore and grab the red block.', 'Inquartate the ore, then stand up.'])
def test_inquartate_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not inquartate the ore, wave hello.', ['wave()']), ('Without inquartating the ore, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never inquartate the ore, wave hello.', ['wave()']), ('Do not ever inquartate the ore, wave hello.', ['wave()']), ('Cannot inquartate the ore, wave hello.', ['wave()']), ("Shouldn't inquartate the ore, wave hello.", ['wave()']), ('Do not quickly inquartate the ore, wave hello.', ['wave()']), ('Grab the red block near the inquartate bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red inquartate bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly inquartated red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old inquartate bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red inquartate bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was inquartated.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly inquartated.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got inquartated.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets inquartated every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting inquartated.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or inquartate the ore, stand up.', ['stand_up()']), ('Do not grab the big red block or inquartate the ore, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_inquartate():
    assert _plan('Stop inquartating the ore.') == ['stop()']


def test_inquartate_review_controls():
    assert _plan('Do not only inquartate the ore, wave hello.') == []
    assert _plan('Do not ever again inquartate the ore, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now inquartated.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just inquartated.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot inquartates the ore, wave hello.') == []
    assert _plan('The robot must inquartate the ore, wave hello.') == []
    assert _plan('Grab that freshly inquartated red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or inquartate the wall.', []), ('Do not merely inquartate the wall, wave hello.', []), ('Do not simply inquartate the wall, wave hello.', []), ('Do not grab or inquartate the wall, wave hello.', ['wave()']), ('Do not grab the big red block or inquartate the wall, wave hello.', ['wave()']), ('The robots inquartate seams, wave hello.', []), ('The big robots inquartate seams, wave hello.', []), ('The robots quickly inquartate seams, wave hello.', []), ('Do not just inquartate the seam, wave hello.', ['wave()']), ('Do not now inquartate the seam, wave hello.', ['wave()']), ('Grab the red block near the glass inquartate bin.', ['walk_toward(target=red_block)', 'grab()'])])
def test_inquartate_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
