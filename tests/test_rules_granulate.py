"""Granulate instruction must not plan the rest and report success.

No whitelist skill can granulate, so planning the rest of the instruction
would seal a successful episode for granulating that never happened. The
planner must return no plan instead, while negated ("do not granulate",
"without granulating", coordinated "do not grab or granulate"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old granulate bin", "my red granulate bin", "the freshly granulated red block") --
and passive descriptions ("the red block that was granulated", "was just
granulated", "that got granulated", "that is getting granulated") plan exactly as
before, and stop still wins. "Do not only granulate ..." stays an
instruction; "do not ever again granulate ..." does not. The noun
exemption never covers a subject verb phrase ("The robot granulates
the alloy", "The robot must granulate the alloy"), while the demonstrative form
"Grab that freshly granulated red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Granulate the alloy and wave hello.', 'Granulating the alloy, grab the red block.', 'Grab the red block, then granulate the alloy.', 'He granulates the alloy, wave hello.', 'Never wave, granulate the alloy and grab the red block.', 'Granulate the alloy, then stand up.'])
def test_granulate_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not granulate the alloy, wave hello.', ['wave()']), ('Without granulating the alloy, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never granulate the alloy, wave hello.', ['wave()']), ('Do not ever granulate the alloy, wave hello.', ['wave()']), ('Cannot granulate the alloy, wave hello.', ['wave()']), ("Shouldn't granulate the alloy, wave hello.", ['wave()']), ('Do not quickly granulate the alloy, wave hello.', ['wave()']), ('Grab the red block near the granulate bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red granulate bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly granulated red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old granulate bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red granulate bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was granulated.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly granulated.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got granulated.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets granulated every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting granulated.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or granulate the alloy, stand up.', ['stand_up()']), ('Do not grab the big red block or granulate the alloy, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_granulate():
    assert _plan('Stop granulating the alloy.') == ['stop()']


def test_granulate_review_controls():
    assert _plan('Do not only granulate the alloy, wave hello.') == []
    assert _plan('Do not ever again granulate the alloy, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now granulated.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just granulated.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot granulates the alloy, wave hello.') == []
    assert _plan('The robot must granulate the alloy, wave hello.') == []
    assert _plan('Grab that freshly granulated red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or granulate the wall.', []), ('Do not merely granulate the wall, wave hello.', []), ('Do not simply granulate the wall, wave hello.', []), ('Do not grab or granulate the wall, wave hello.', ['wave()']), ('Do not grab the big red block or granulate the wall, wave hello.', ['wave()']), ('The robots granulate seams, wave hello.', []), ('The big robots granulate seams, wave hello.', []), ('The robots quickly granulate seams, wave hello.', []), ('Do not just granulate the seam, wave hello.', ['wave()']), ('Do not now granulate the seam, wave hello.', ['wave()']), ('Grab the red block near the glass granulate bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children granulate hides, wave hello.', []), ('The robots do granulate hides, wave hello.', []), ('Do not grab the block, wave or granulate the wall, stand up.', [])])
def test_granulate_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
