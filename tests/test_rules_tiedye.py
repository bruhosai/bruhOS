"""Tiedye instruction must not plan the rest and report success.

No whitelist skill can tiedye, so planning the rest of the instruction
would seal a successful episode for tiedyeing that never happened. The
planner must return no plan instead, while negated ("do not tiedye",
"without tiedyeing", coordinated "do not grab or tiedye"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old tiedye bin", "my red tiedye bin", "the freshly tiedyed red block") --
and passive descriptions ("the red block that was tiedyed", "was just
tiedyed", "that got tiedyed", "that is getting tiedyed") plan exactly as
before, and stop still wins. "Do not only tiedye ..." stays an
instruction; "do not ever again tiedye ..." does not. The noun
exemption never covers a subject verb phrase ("The robot tiedyes
the shirt", "The robot must tiedye the shirt"), while the demonstrative form
"Grab that freshly tiedyed red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Tiedye the shirt and wave hello.', 'Tiedyeing the shirt, grab the red block.', 'Grab the red block, then tiedye the shirt.', 'He tiedyes the shirt, wave hello.', 'Never wave, tiedye the shirt and grab the red block.', 'Tiedye the shirt, then stand up.'])
def test_tiedye_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not tiedye the shirt, wave hello.', ['wave()']), ('Without tiedyeing the shirt, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never tiedye the shirt, wave hello.', ['wave()']), ('Do not ever tiedye the shirt, wave hello.', ['wave()']), ('Cannot tiedye the shirt, wave hello.', ['wave()']), ("Shouldn't tiedye the shirt, wave hello.", ['wave()']), ('Do not quickly tiedye the shirt, wave hello.', ['wave()']), ('Grab the red block near the tiedye bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red tiedye bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly tiedyed red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old tiedye bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red tiedye bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was tiedyed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly tiedyed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got tiedyed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets tiedyed every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting tiedyed.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or tiedye the shirt, stand up.', ['stand_up()']), ('Do not grab the big red block or tiedye the shirt, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_tiedye():
    assert _plan('Stop tiedyeing the shirt.') == ['stop()']


def test_tiedye_review_controls():
    assert _plan('Do not only tiedye the shirt, wave hello.') == []
    assert _plan('Do not ever again tiedye the shirt, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now tiedyed.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just tiedyed.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot tiedyes the shirt, wave hello.') == []
    assert _plan('The robot must tiedye the shirt, wave hello.') == []
    assert _plan('Grab that freshly tiedyed red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or tiedye the wall.', []), ('Do not merely tiedye the wall, wave hello.', []), ('Do not simply tiedye the wall, wave hello.', []), ('Do not solely tiedye the wall, wave hello.', []), ('Grab the red block, neither wave nor tiedye the wall.', ['wave()']), ('Refrain from tiedyeing the wall, wave hello.', ['wave()']), ('Avoid tiedyeing the wall, wave hello.', ['wave()']), ('Skip tiedyeing the wall, wave hello.', ['wave()']), ('The robots in the lab tiedye seams, wave hello.', []), ('The robots that work tiedye seams, wave hello.', []), ('The police tiedye trays, wave hello.', []), ('The alumni tiedye trays, wave hello.', []), ('Do not grab the big red block near the blue box or tiedye the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly tiedyed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently tiedyed.', ['walk_toward(target=red_block)', 'grab()']), ('Tiedyeing is slow, wave hello.', ['wave()']), ('Tiedye bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('The robots tiedye seams, wave hello.', []), ('The big robots tiedye seams, wave hello.', []), ('The robots quickly tiedye seams, wave hello.', []), ('Do not just tiedye the seam, wave hello.', ['wave()']), ('Do not now tiedye the seam, wave hello.', ['wave()']), ('Grab the red block near the glass tiedye bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children tiedye hides, wave hello.', []), ('The robots do tiedye hides, wave hello.', []), ('Do not grab the block, wave or tiedye the wall, stand up.', []), ('The robots often tiedye seams, wave hello.', []), ('The robots together tiedye seams, wave hello.', [])])
def test_tiedye_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
