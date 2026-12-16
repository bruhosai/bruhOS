"""Lard instruction must not plan the rest and report success.

No whitelist skill can lard, so planning the rest of the instruction
would seal a successful episode for larding that never happened. The
planner must return no plan instead, while negated ("do not lard",
"without larding", coordinated "do not grab or lard"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old lard bin", "my red lard bin", "the freshly larded red block") --
and passive descriptions ("the red block that was larded", "was just
larded", "that got larded", "that is getting larded") plan exactly as
before, and stop still wins. "Do not only lard ..." stays an
instruction; "do not ever again lard ..." does not. The noun
exemption never covers a subject verb phrase ("The robot lards
the pork", "The robot must lard the pork"), while the demonstrative form
"Grab that freshly larded red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Lard the pork and wave hello.', 'Larding the pork, grab the red block.', 'Grab the red block, then lard the pork.', 'He lards the pork, wave hello.', 'Never wave, lard the pork and grab the red block.', 'Lard the pork, then stand up.'])
def test_lard_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not lard the pork, wave hello.', ['wave()']), ('Without larding the pork, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never lard the pork, wave hello.', ['wave()']), ('Do not ever lard the pork, wave hello.', ['wave()']), ('Cannot lard the pork, wave hello.', ['wave()']), ("Shouldn't lard the pork, wave hello.", ['wave()']), ('Do not quickly lard the pork, wave hello.', ['wave()']), ('Grab the red block near the lard bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red lard bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly larded red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old lard bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red lard bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was larded.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly larded.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got larded.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets larded every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting larded.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or lard the pork, stand up.', ['stand_up()']), ('Do not grab the big red block or lard the pork, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_lard():
    assert _plan('Stop larding the pork.') == ['stop()']


def test_lard_review_controls():
    assert _plan('Do not only lard the pork, wave hello.') == []
    assert _plan('Do not ever again lard the pork, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now larded.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just larded.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot lards the pork, wave hello.') == []
    assert _plan('The robot must lard the pork, wave hello.') == []
    assert _plan('Grab that freshly larded red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or lard the wall.', []), ('Do not merely lard the wall, wave hello.', []), ('Do not simply lard the wall, wave hello.', []), ('Do not solely lard the wall, wave hello.', []), ('Do not grab or lard the wall, wave hello.', ['wave()']), ('Do not grab the big red block or lard the wall, wave hello.', ['wave()']), ('The robots lard seams, wave hello.', []), ('The big robots lard seams, wave hello.', []), ('The robots quickly lard seams, wave hello.', []), ('Do not just lard the seam, wave hello.', ['wave()']), ('Do not now lard the seam, wave hello.', ['wave()']), ('Grab the red block near the glass lard bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children lard hides, wave hello.', []), ('The robots do lard hides, wave hello.', []), ('Do not grab the block, wave or lard the wall, stand up.', [])])
def test_lard_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
