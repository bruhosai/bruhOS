"""Tessellate instruction must not plan the rest and report success.

No whitelist skill can tessellate, so planning the rest of the instruction
would seal a successful episode for tessellating that never happened. The
planner must return no plan instead, while negated ("do not tessellate",
"without tessellating", coordinated "do not grab or tessellate"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old tessellate bin", "my red tessellate bin", "the freshly tessellated red block") --
and passive descriptions ("the red block that was tessellated", "was just
tessellated", "that got tessellated", "that is getting tessellated") plan exactly as
before, and stop still wins. "Do not only tessellate ..." stays an
instruction; "do not ever again tessellate ..." does not. The noun
exemption never covers a subject verb phrase ("The robot tessellates
the floor", "The robot must tessellate the floor"), while the demonstrative form
"Grab that freshly tessellated red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Tessellate the floor and wave hello.', 'Tessellating the floor, grab the red block.', 'Grab the red block, then tessellate the floor.', 'He tessellates the floor, wave hello.', 'Never wave, tessellate the floor and grab the red block.', 'Tessellate the floor, then stand up.'])
def test_tessellate_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not tessellate the floor, wave hello.', ['wave()']), ('Without tessellating the floor, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never tessellate the floor, wave hello.', ['wave()']), ('Do not ever tessellate the floor, wave hello.', ['wave()']), ('Cannot tessellate the floor, wave hello.', ['wave()']), ("Shouldn't tessellate the floor, wave hello.", ['wave()']), ('Do not quickly tessellate the floor, wave hello.', ['wave()']), ('Grab the red block near the tessellate bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red tessellate bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly tessellated red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old tessellate bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red tessellate bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was tessellated.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly tessellated.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got tessellated.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets tessellated every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting tessellated.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or tessellate the floor, stand up.', ['stand_up()']), ('Do not grab the big red block or tessellate the floor, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_tessellate():
    assert _plan('Stop tessellating the floor.') == ['stop()']


def test_tessellate_review_controls():
    assert _plan('Do not only tessellate the floor, wave hello.') == []
    assert _plan('Do not ever again tessellate the floor, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now tessellated.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just tessellated.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot tessellates the floor, wave hello.') == []
    assert _plan('The robot must tessellate the floor, wave hello.') == []
    assert _plan('Grab that freshly tessellated red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or tessellate the wall.', []), ('Do not merely tessellate the wall, wave hello.', []), ('Do not simply tessellate the wall, wave hello.', []), ('Do not grab or tessellate the wall, wave hello.', ['wave()']), ('Do not grab the big red block or tessellate the wall, wave hello.', ['wave()']), ('The robots tessellate seams, wave hello.', []), ('The big robots tessellate seams, wave hello.', []), ('The robots quickly tessellate seams, wave hello.', []), ('Do not just tessellate the seam, wave hello.', ['wave()']), ('Do not now tessellate the seam, wave hello.', ['wave()']), ('Grab the red block near the glass tessellate bin.', ['walk_toward(target=red_block)', 'grab()'])])
def test_tessellate_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
