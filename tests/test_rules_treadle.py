"""Treadle instruction must not plan the rest and report success.

No whitelist skill can treadle, so planning the rest of the instruction
would seal a successful episode for treadling that never happened. The
planner must return no plan instead, while negated ("do not treadle",
"without treadling", coordinated "do not grab or treadle"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old treadle bin", "my red treadle bin", "the freshly treadled red block") --
and passive descriptions ("the red block that was treadled", "was just
treadled", "that got treadled", "that is getting treadled") plan exactly as
before, and stop still wins. "Do not only treadle ..." stays an
instruction; "do not ever again treadle ..." does not. The noun
exemption never covers a subject verb phrase ("The robot treadles
the loom", "The robot must treadle the loom"), while the demonstrative form
"Grab that freshly treadled red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Treadle the loom and wave hello.', 'Treadling the loom, grab the red block.', 'Grab the red block, then treadle the loom.', 'He treadles the loom, wave hello.', 'Never wave, treadle the loom and grab the red block.', 'Treadle the loom, then stand up.'])
def test_treadle_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not treadle the loom, wave hello.', ['wave()']), ('Without treadling the loom, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never treadle the loom, wave hello.', ['wave()']), ('Do not ever treadle the loom, wave hello.', ['wave()']), ('Cannot treadle the loom, wave hello.', ['wave()']), ("Shouldn't treadle the loom, wave hello.", ['wave()']), ('Do not quickly treadle the loom, wave hello.', ['wave()']), ('Grab the red block near the treadle bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red treadle bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly treadled red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old treadle bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red treadle bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was treadled.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly treadled.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got treadled.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets treadled every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting treadled.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or treadle the loom, stand up.', ['stand_up()']), ('Do not grab the big red block or treadle the loom, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_treadle():
    assert _plan('Stop treadling the loom.') == ['stop()']


def test_treadle_review_controls():
    assert _plan('Do not only treadle the loom, wave hello.') == []
    assert _plan('Do not ever again treadle the loom, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now treadled.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just treadled.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot treadles the loom, wave hello.') == []
    assert _plan('The robot must treadle the loom, wave hello.') == []
    assert _plan('Grab that freshly treadled red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or treadle the wall.', []), ('Do not merely treadle the wall, wave hello.', []), ('Do not simply treadle the wall, wave hello.', []), ('Do not solely treadle the wall, wave hello.', []), ('Do not grab or treadle the wall, wave hello.', ['wave()']), ('Do not grab the big red block or treadle the wall, wave hello.', ['wave()']), ('Grab the red block, neither wave nor treadle the wall.', ['walk_toward(target=red_block)', 'grab()']), ('Refrain from treadling the wall, wave hello.', ['wave()']), ('Avoid treadling the wall, wave hello.', ['wave()']), ('Skip treadling the wall, wave hello.', ['wave()']), ('The robots in the lab treadle seams, wave hello.', []), ('The robots that work treadle seams, wave hello.', []), ('The police treadle trays, wave hello.', []), ('The alumni treadle trays, wave hello.', []), ('Do not grab the big red block near the blue box or treadle the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly treadled.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently treadled.', ['walk_toward(target=red_block)', 'grab()']), ('Treadling is slow, wave hello.', ['wave()']), ('Treadle bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the treadles.', ['walk_toward(target=red_block)', 'grab()']), ('Get the interlining treadled, wave hello.', []), ('Do a treadle wave.', []), ('Do not grab and treadle the wall, wave hello.', ['wave()']), ('Do not under any circumstances treadle the wall, wave hello.', ['wave()']), ('Tr eadle the wall and wave hello.', []), ('Do not tr eadle the wall, wave hello.', ['wave()']), ('The robots treadle seams, wave hello.', []), ('The big robots treadle seams, wave hello.', []), ('The robots quickly treadle seams, wave hello.', []), ('Do not just treadle the seam, wave hello.', ['wave()']), ('Do not now treadle the seam, wave hello.', ['wave()']), ('Grab the red block near the glass treadle bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children treadle hides, wave hello.', []), ('The robots do treadle hides, wave hello.', []), ('Do not grab the block, wave or treadle the wall, stand up.', []), ('The robots often treadle seams, wave hello.', []), ('The robots together treadle seams, wave hello.', [])])
def test_treadle_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
