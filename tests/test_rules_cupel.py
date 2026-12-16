"""Cupel instruction must not plan the rest and report success.

No whitelist skill can cupel, so planning the rest of the instruction
would seal a successful episode for cupeling that never happened. The
planner must return no plan instead, while negated ("do not cupel",
"without cupeling", coordinated "do not grab or cupel"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old cupel bin", "my red cupel bin", "the freshly cupelled red block") --
and passive descriptions ("the red block that was cupelled", "was just
cupelled", "that got cupelled", "that is getting cupelled") plan exactly as
before, and stop still wins. "Do not only cupel ..." stays an
instruction; "do not ever again cupel ..." does not. The noun
exemption never covers a subject verb phrase ("The robot cupels
the ore", "The robot must cupel the ore"), while the demonstrative form
"Grab that freshly cupelled red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Cupel the ore and wave hello.', 'Cupeling the ore, grab the red block.', 'Grab the red block, then cupel the ore.', 'He cupels the ore, wave hello.', 'Never wave, cupel the ore and grab the red block.', 'Cupel the ore, then stand up.'])
def test_cupel_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not cupel the ore, wave hello.', ['wave()']), ('Without cupeling the ore, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never cupel the ore, wave hello.', ['wave()']), ('Do not ever cupel the ore, wave hello.', ['wave()']), ('Cannot cupel the ore, wave hello.', ['wave()']), ("Shouldn't cupel the ore, wave hello.", ['wave()']), ('Do not quickly cupel the ore, wave hello.', ['wave()']), ('Grab the red block near the cupel bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red cupel bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly cupelled red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old cupel bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red cupel bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was cupelled.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly cupelled.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got cupelled.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets cupelled every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting cupelled.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or cupel the ore, stand up.', ['stand_up()']), ('Do not grab the big red block or cupel the ore, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_cupel():
    assert _plan('Stop cupeling the ore.') == ['stop()']


def test_cupel_review_controls():
    assert _plan('Do not only cupel the ore, wave hello.') == []
    assert _plan('Do not ever again cupel the ore, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now cupelled.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just cupelled.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot cupels the ore, wave hello.') == []
    assert _plan('The robot must cupel the ore, wave hello.') == []
    assert _plan('Grab that freshly cupelled red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or cupel the wall.', []), ('Do not merely cupel the wall, wave hello.', []), ('Do not simply cupel the wall, wave hello.', []), ('Do not solely cupel the wall, wave hello.', []), ('Do not grab or cupel the wall, wave hello.', ['wave()']), ('Do not grab the big red block or cupel the wall, wave hello.', ['wave()']), ('The robots cupel seams, wave hello.', []), ('The big robots cupel seams, wave hello.', []), ('The robots quickly cupel seams, wave hello.', []), ('Do not just cupel the seam, wave hello.', ['wave()']), ('Do not now cupel the seam, wave hello.', ['wave()']), ('Grab the red block near the glass cupel bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children cupel hides, wave hello.', []), ('The robots do cupel hides, wave hello.', []), ('Do not grab the block, wave or cupel the wall, stand up.', [])])
def test_cupel_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
