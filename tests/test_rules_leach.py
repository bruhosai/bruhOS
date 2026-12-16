"""Leach instruction must not plan the rest and report success.

No whitelist skill can leach, so planning the rest of the instruction
would seal a successful episode for leaching that never happened. The
planner must return no plan instead, while negated ("do not leach",
"without leaching", coordinated "do not grab or leach"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old leach bin", "my red leach bin", "the freshly leached red block") --
and passive descriptions ("the red block that was leached", "was just
leached", "that got leached", "that is getting leached") plan exactly as
before, and stop still wins. "Do not only leach ..." stays an
instruction; "do not ever again leach ..." does not. The noun
exemption never covers a subject verb phrase ("The robot leaches
the ore", "The robot must leach the ore"), while the demonstrative form
"Grab that freshly leached red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Leach the ore and wave hello.', 'Leaching the ore, grab the red block.', 'Grab the red block, then leach the ore.', 'He leaches the ore, wave hello.', 'Never wave, leach the ore and grab the red block.', 'Leach the ore, then stand up.'])
def test_leach_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not leach the ore, wave hello.', ['wave()']), ('Without leaching the ore, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never leach the ore, wave hello.', ['wave()']), ('Do not ever leach the ore, wave hello.', ['wave()']), ('Cannot leach the ore, wave hello.', ['wave()']), ("Shouldn't leach the ore, wave hello.", ['wave()']), ('Do not quickly leach the ore, wave hello.', ['wave()']), ('Grab the red block near the leach bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red leach bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly leached red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old leach bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red leach bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was leached.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly leached.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got leached.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets leached every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting leached.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or leach the ore, stand up.', ['stand_up()']), ('Do not grab the big red block or leach the ore, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_leach():
    assert _plan('Stop leaching the ore.') == ['stop()']


def test_leach_review_controls():
    assert _plan('Do not only leach the ore, wave hello.') == []
    assert _plan('Do not ever again leach the ore, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now leached.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just leached.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot leaches the ore, wave hello.') == []
    assert _plan('The robot must leach the ore, wave hello.') == []
    assert _plan('Grab that freshly leached red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or leach the wall.', []), ('Do not merely leach the wall, wave hello.', []), ('Do not simply leach the wall, wave hello.', []), ('Do not solely leach the wall, wave hello.', []), ('Do not grab or leach the wall, wave hello.', ['wave()']), ('Do not grab the big red block or leach the wall, wave hello.', ['wave()']), ('The robots leach seams, wave hello.', []), ('The big robots leach seams, wave hello.', []), ('The robots quickly leach seams, wave hello.', []), ('Do not just leach the seam, wave hello.', ['wave()']), ('Do not now leach the seam, wave hello.', ['wave()']), ('Grab the red block near the glass leach bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children leach hides, wave hello.', []), ('The robots do leach hides, wave hello.', []), ('Do not grab the block, wave or leach the wall, stand up.', [])])
def test_leach_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
