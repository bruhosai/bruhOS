"""Aluminize instruction must not plan the rest and report success.

No whitelist skill can aluminize, so planning the rest of the instruction
would seal a successful episode for aluminizing that never happened. The
planner must return no plan instead, while negated ("do not aluminize",
"without aluminizing", coordinated "do not grab or aluminize"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old aluminize bin", "my red aluminize bin", "the freshly aluminized red block") --
and passive descriptions ("the red block that was aluminized", "was just
aluminized", "that got aluminized", "that is getting aluminized") plan exactly as
before, and stop still wins. "Do not only aluminize ..." stays an
instruction; "do not ever again aluminize ..." does not. The noun
exemption never covers a subject verb phrase ("The robot aluminizes
the steel", "The robot must aluminize the steel"), while the demonstrative form
"Grab that freshly aluminized red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Aluminize the steel and wave hello.', 'Aluminizing the steel, grab the red block.', 'Grab the red block, then aluminize the steel.', 'He aluminizes the steel, wave hello.', 'Never wave, aluminize the steel and grab the red block.', 'Aluminize the steel, then stand up.'])
def test_aluminize_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not aluminize the steel, wave hello.', ['wave()']), ('Without aluminizing the steel, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never aluminize the steel, wave hello.', ['wave()']), ('Do not ever aluminize the steel, wave hello.', ['wave()']), ('Cannot aluminize the steel, wave hello.', ['wave()']), ("Shouldn't aluminize the steel, wave hello.", ['wave()']), ('Do not quickly aluminize the steel, wave hello.', ['wave()']), ('Grab the red block near the aluminize bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red aluminize bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly aluminized red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old aluminize bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red aluminize bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was aluminized.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly aluminized.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got aluminized.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets aluminized every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting aluminized.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or aluminize the steel, stand up.', ['stand_up()']), ('Do not grab the big red block or aluminize the steel, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_aluminize():
    assert _plan('Stop aluminizing the steel.') == ['stop()']


def test_aluminize_review_controls():
    assert _plan('Do not only aluminize the steel, wave hello.') == []
    assert _plan('Do not ever again aluminize the steel, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now aluminized.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just aluminized.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot aluminizes the steel, wave hello.') == []
    assert _plan('The robot must aluminize the steel, wave hello.') == []
    assert _plan('Grab that freshly aluminized red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or aluminize the wall.', []), ('Do not merely aluminize the wall, wave hello.', []), ('Do not simply aluminize the wall, wave hello.', []), ('Do not solely aluminize the wall, wave hello.', []), ('Do not grab or aluminize the wall, wave hello.', ['wave()']), ('Do not grab the big red block or aluminize the wall, wave hello.', ['wave()']), ('Grab the red block, neither wave nor aluminize the wall.', ['walk_toward(target=red_block)', 'grab()']), ('Refrain from aluminizing the wall, wave hello.', ['wave()']), ('Avoid aluminizing the wall, wave hello.', ['wave()']), ('Skip aluminizing the wall, wave hello.', ['wave()']), ('The robots aluminize seams, wave hello.', []), ('The big robots aluminize seams, wave hello.', []), ('The robots quickly aluminize seams, wave hello.', []), ('Do not just aluminize the seam, wave hello.', ['wave()']), ('Do not now aluminize the seam, wave hello.', ['wave()']), ('Grab the red block near the glass aluminize bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children aluminize hides, wave hello.', []), ('The robots do aluminize hides, wave hello.', []), ('Do not grab the block, wave or aluminize the wall, stand up.', [])])
def test_aluminize_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or aluminize the wall.', []), ('Do not merely aluminize the wall, wave hello.', []), ('Do not simply aluminize the wall, wave hello.', []), ('Do not solely aluminize the wall, wave hello.', []), ('Do not grab or aluminize the wall, wave hello.', ['wave()']), ('Do not grab the big red block or aluminize the wall, wave hello.', ['wave()']), ('Grab the red block, neither wave nor aluminize the wall.', ['walk_toward(target=red_block)', 'grab()']), ('Refrain from aluminizing the wall, wave hello.', ['wave()']), ('Avoid aluminizing the wall, wave hello.', ['wave()']), ('Skip aluminizing the wall, wave hello.', ['wave()']), ('The robots in the lab aluminize seams, wave hello.', []), ('The robots that work aluminize seams, wave hello.', []), ('The police aluminize trays, wave hello.', []), ('The alumni aluminize trays, wave hello.', []), ('Do not grab the big red block near the blue box or aluminize the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly aluminized.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently aluminized.', ['walk_toward(target=red_block)', 'grab()']), ('Aluminizing is slow, wave hello.', ['wave()']), ('Aluminize bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('The robots aluminize seams, wave hello.', []), ('The big robots aluminize seams, wave hello.', []), ('The robots quickly aluminize seams, wave hello.', []), ('Do not just aluminize the seam, wave hello.', ['wave()']), ('Do not now aluminize the seam, wave hello.', ['wave()']), ('Grab the red block near the glass aluminize bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children aluminize hides, wave hello.', []), ('The robots do aluminize hides, wave hello.', []), ('Do not grab the block, wave or aluminize the wall, stand up.', []), ('The robots often aluminize seams, wave hello.', []), ('The robots together aluminize seams, wave hello.', [])])
def test_aluminize_clause_boundary_and_merely_controls(text, expected):
    assert _plan(text) == expected
