"""Mezzotint instruction must not plan the rest and report success.

No whitelist skill can mezzotint, so planning the rest of the instruction
would seal a successful episode for mezzotinting that never happened. The
planner must return no plan instead, while negated ("do not mezzotint",
"without mezzotinting", coordinated "do not grab or mezzotint"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old mezzotint bin", "my red mezzotint bin", "the freshly mezzotinted red block") --
and passive descriptions ("the red block that was mezzotinted", "was just
mezzotinted", "that got mezzotinted", "that is getting mezzotinted") plan exactly as
before, and stop still wins. "Do not only mezzotint ..." stays an
instruction; "do not ever again mezzotint ..." does not. The noun
exemption never covers a subject verb phrase ("The robot mezzotints
the plate", "The robot must mezzotint the plate"), while the demonstrative form
"Grab that freshly mezzotinted red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Mezzotint the plate and wave hello.', 'Mezzotinting the plate, grab the red block.', 'Grab the red block, then mezzotint the plate.', 'He mezzotints the plate, wave hello.', 'Never wave, mezzotint the plate and grab the red block.', 'Mezzotint the plate, then stand up.'])
def test_mezzotint_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not mezzotint the plate, wave hello.', ['wave()']), ('Without mezzotinting the plate, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never mezzotint the plate, wave hello.', ['wave()']), ('Do not ever mezzotint the plate, wave hello.', ['wave()']), ('Cannot mezzotint the plate, wave hello.', ['wave()']), ("Shouldn't mezzotint the plate, wave hello.", ['wave()']), ('Do not quickly mezzotint the plate, wave hello.', ['wave()']), ('Grab the red block near the mezzotint bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red mezzotint bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly mezzotinted red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old mezzotint bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red mezzotint bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was mezzotinted.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly mezzotinted.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got mezzotinted.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets mezzotinted every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting mezzotinted.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or mezzotint the plate, stand up.', ['stand_up()']), ('Do not grab the big red block or mezzotint the plate, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_mezzotint():
    assert _plan('Stop mezzotinting the plate.') == ['stop()']


def test_mezzotint_review_controls():
    assert _plan('Do not only mezzotint the plate, wave hello.') == []
    assert _plan('Do not ever again mezzotint the plate, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now mezzotinted.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just mezzotinted.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot mezzotints the plate, wave hello.') == []
    assert _plan('The robot must mezzotint the plate, wave hello.') == []
    assert _plan('Grab that freshly mezzotinted red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or mezzotint the wall.', []), ('Do not merely mezzotint the wall, wave hello.', []), ('Do not simply mezzotint the wall, wave hello.', []), ('Do not solely mezzotint the wall, wave hello.', []), ('Grab the red block, neither wave nor mezzotint the wall.', ['wave()']), ('Refrain from mezzotinting the wall, wave hello.', ['wave()']), ('Avoid mezzotinting the wall, wave hello.', ['wave()']), ('Skip mezzotinting the wall, wave hello.', ['wave()']), ('The robots in the lab mezzotint seams, wave hello.', []), ('The robots that work mezzotint seams, wave hello.', []), ('The police mezzotint trays, wave hello.', []), ('The alumni mezzotint trays, wave hello.', []), ('Do not grab the big red block near the blue box or mezzotint the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly mezzotinted.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently mezzotinted.', ['walk_toward(target=red_block)', 'grab()']), ('Mezzotinting is slow, wave hello.', ['wave()']), ('Mezzotint bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('The robots mezzotint seams, wave hello.', []), ('The big robots mezzotint seams, wave hello.', []), ('The robots quickly mezzotint seams, wave hello.', []), ('Do not just mezzotint the seam, wave hello.', ['wave()']), ('Do not now mezzotint the seam, wave hello.', ['wave()']), ('Grab the red block near the glass mezzotint bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children mezzotint hides, wave hello.', []), ('The robots do mezzotint hides, wave hello.', []), ('Do not grab the block, wave or mezzotint the wall, stand up.', []), ('The robots often mezzotint seams, wave hello.', []), ('The robots together mezzotint seams, wave hello.', [])])
def test_mezzotint_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
