"""Amalgamate instruction must not plan the rest and report success.

No whitelist skill can amalgamate, so planning the rest of the instruction
would seal a successful episode for amalgamating that never happened. The
planner must return no plan instead, while negated ("do not amalgamate",
"without amalgamating", coordinated "do not grab or amalgamate"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old amalgamate bin", "my red amalgamate bin", "the freshly amalgamated red block") --
and passive descriptions ("the red block that was amalgamated", "was just
amalgamated", "that got amalgamated", "that is getting amalgamated") plan exactly as
before, and stop still wins. "Do not only amalgamate ..." stays an
instruction; "do not ever again amalgamate ..." does not. The noun
exemption never covers a subject verb phrase ("The robot amalgamates
the ore", "The robot must amalgamate the ore"), while the demonstrative form
"Grab that freshly amalgamated red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Amalgamate the ore and wave hello.', 'Amalgamating the ore, grab the red block.', 'Grab the red block, then amalgamate the ore.', 'He amalgamates the ore, wave hello.', 'Never wave, amalgamate the ore and grab the red block.', 'Amalgamate the ore, then stand up.'])
def test_amalgamate_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not amalgamate the ore, wave hello.', ['wave()']), ('Without amalgamating the ore, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never amalgamate the ore, wave hello.', ['wave()']), ('Do not ever amalgamate the ore, wave hello.', ['wave()']), ('Cannot amalgamate the ore, wave hello.', ['wave()']), ("Shouldn't amalgamate the ore, wave hello.", ['wave()']), ('Do not quickly amalgamate the ore, wave hello.', ['wave()']), ('Grab the red block near the amalgamate bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red amalgamate bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly amalgamated red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old amalgamate bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red amalgamate bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was amalgamated.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly amalgamated.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got amalgamated.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets amalgamated every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting amalgamated.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or amalgamate the ore, stand up.', ['stand_up()']), ('Do not grab the big red block or amalgamate the ore, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_amalgamate():
    assert _plan('Stop amalgamating the ore.') == ['stop()']


def test_amalgamate_review_controls():
    assert _plan('Do not only amalgamate the ore, wave hello.') == []
    assert _plan('Do not ever again amalgamate the ore, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now amalgamated.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just amalgamated.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot amalgamates the ore, wave hello.') == []
    assert _plan('The robot must amalgamate the ore, wave hello.') == []
    assert _plan('Grab that freshly amalgamated red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or amalgamate the wall.', []), ('Do not merely amalgamate the wall, wave hello.', []), ('Do not simply amalgamate the wall, wave hello.', []), ('Do not grab or amalgamate the wall, wave hello.', ['wave()']), ('Do not grab the big red block or amalgamate the wall, wave hello.', ['wave()']), ('The robots amalgamate seams, wave hello.', []), ('The big robots amalgamate seams, wave hello.', []), ('The robots quickly amalgamate seams, wave hello.', []), ('Do not just amalgamate the seam, wave hello.', ['wave()']), ('Do not now amalgamate the seam, wave hello.', ['wave()']), ('Grab the red block near the glass amalgamate bin.', ['walk_toward(target=red_block)', 'grab()'])])
def test_amalgamate_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
