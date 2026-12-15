"""Sherardize instruction must not plan the rest and report success.

No whitelist skill can sherardize, so planning the rest of the instruction
would seal a successful episode for sherardizing that never happened. The
planner must return no plan instead, while negated ("do not sherardize",
"without sherardizing", coordinated "do not grab or sherardize"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old sherardize bin", "my red sherardize bin", "the freshly sherardized red block") --
and passive descriptions ("the red block that was sherardized", "was just
sherardized", "that got sherardized", "that is getting sherardized") plan exactly as
before, and stop still wins. "Do not only sherardize ..." stays an
instruction; "do not ever again sherardize ..." does not. The noun
exemption never covers a subject verb phrase ("The robot sherardizes
the steel", "The robot must sherardize the steel"), while the demonstrative form
"Grab that freshly sherardized red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Sherardize the steel and wave hello.', 'Sherardizing the steel, grab the red block.', 'Grab the red block, then sherardize the steel.', 'He sherardizes the steel, wave hello.', 'Never wave, sherardize the steel and grab the red block.', 'Sherardize the steel, then stand up.'])
def test_sherardize_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not sherardize the steel, wave hello.', ['wave()']), ('Without sherardizing the steel, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never sherardize the steel, wave hello.', ['wave()']), ('Do not ever sherardize the steel, wave hello.', ['wave()']), ('Cannot sherardize the steel, wave hello.', ['wave()']), ("Shouldn't sherardize the steel, wave hello.", ['wave()']), ('Do not quickly sherardize the steel, wave hello.', ['wave()']), ('Grab the red block near the sherardize bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red sherardize bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly sherardized red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old sherardize bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red sherardize bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was sherardized.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly sherardized.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got sherardized.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets sherardized every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting sherardized.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or sherardize the steel, stand up.', ['stand_up()']), ('Do not grab the big red block or sherardize the steel, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_sherardize():
    assert _plan('Stop sherardizing the steel.') == ['stop()']


def test_sherardize_review_controls():
    assert _plan('Do not only sherardize the steel, wave hello.') == []
    assert _plan('Do not ever again sherardize the steel, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now sherardized.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just sherardized.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot sherardizes the steel, wave hello.') == []
    assert _plan('The robot must sherardize the steel, wave hello.') == []
    assert _plan('Grab that freshly sherardized red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or sherardize the wall.', []), ('Do not merely sherardize the wall, wave hello.', []), ('Do not simply sherardize the wall, wave hello.', []), ('Do not solely sherardize the wall, wave hello.', []), ('Do not grab or sherardize the wall, wave hello.', ['wave()']), ('Do not grab the big red block or sherardize the wall, wave hello.', ['wave()']), ('Grab the red block, neither wave nor sherardize the wall.', ['walk_toward(target=red_block)', 'grab()']), ('Refrain from sherardizing the wall, wave hello.', ['wave()']), ('Avoid sherardizing the wall, wave hello.', ['wave()']), ('Skip sherardizing the wall, wave hello.', ['wave()']), ('The robots sherardize seams, wave hello.', []), ('The big robots sherardize seams, wave hello.', []), ('The robots quickly sherardize seams, wave hello.', []), ('Do not just sherardize the seam, wave hello.', ['wave()']), ('Do not now sherardize the seam, wave hello.', ['wave()']), ('Grab the red block near the glass sherardize bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children sherardize hides, wave hello.', []), ('The robots do sherardize hides, wave hello.', []), ('Do not grab the block, wave or sherardize the wall, stand up.', [])])
def test_sherardize_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or sherardize the wall.', []), ('Do not merely sherardize the wall, wave hello.', []), ('Do not simply sherardize the wall, wave hello.', []), ('Do not solely sherardize the wall, wave hello.', []), ('Do not grab or sherardize the wall, wave hello.', ['wave()']), ('Do not grab the big red block or sherardize the wall, wave hello.', ['wave()']), ('Grab the red block, neither wave nor sherardize the wall.', ['walk_toward(target=red_block)', 'grab()']), ('Refrain from sherardizing the wall, wave hello.', ['wave()']), ('Avoid sherardizing the wall, wave hello.', ['wave()']), ('Skip sherardizing the wall, wave hello.', ['wave()']), ('The robots in the lab sherardize seams, wave hello.', []), ('The robots that work sherardize seams, wave hello.', []), ('The police sherardize trays, wave hello.', []), ('The alumni sherardize trays, wave hello.', []), ('Do not grab the big red block near the blue box or sherardize the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly sherardized.', ['walk_toward(target=red_block)', 'grab()']), ('The robots sherardize seams, wave hello.', []), ('The big robots sherardize seams, wave hello.', []), ('The robots quickly sherardize seams, wave hello.', []), ('Do not just sherardize the seam, wave hello.', ['wave()']), ('Do not now sherardize the seam, wave hello.', ['wave()']), ('Grab the red block near the glass sherardize bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children sherardize hides, wave hello.', []), ('The robots do sherardize hides, wave hello.', []), ('Do not grab the block, wave or sherardize the wall, stand up.', []), ('The robots often sherardize seams, wave hello.', []), ('The robots together sherardize seams, wave hello.', [])])
def test_sherardize_clause_boundary_and_merely_controls(text, expected):
    assert _plan(text) == expected
