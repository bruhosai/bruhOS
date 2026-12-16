"""Hackle instruction must not plan the rest and report success.

No whitelist skill can hackle, so planning the rest of the instruction
would seal a successful episode for hackling that never happened. The
planner must return no plan instead, while negated ("do not hackle",
"without hackling", coordinated "do not grab or hackle"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old hackle bin", "my red hackle bin", "the freshly hackled red block") --
and passive descriptions ("the red block that was hackled", "was just
hackled", "that got hackled", "that is getting hackled") plan exactly as
before, and stop still wins. "Do not only hackle ..." stays an
instruction; "do not ever again hackle ..." does not. The noun
exemption never covers a subject verb phrase ("The robot hackles
the flax", "The robot must hackle the flax"), while the demonstrative form
"Grab that freshly hackled red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Hackle the flax and wave hello.', 'Hackling the flax, grab the red block.', 'Grab the red block, then hackle the flax.', 'He hackles the flax, wave hello.', 'Never wave, hackle the flax and grab the red block.', 'Hackle the flax, then stand up.'])
def test_hackle_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not hackle the flax, wave hello.', ['wave()']), ('Without hackling the flax, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never hackle the flax, wave hello.', ['wave()']), ('Do not ever hackle the flax, wave hello.', ['wave()']), ('Cannot hackle the flax, wave hello.', ['wave()']), ("Shouldn't hackle the flax, wave hello.", ['wave()']), ('Do not quickly hackle the flax, wave hello.', ['wave()']), ('Grab the red block near the hackle bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red hackle bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly hackled red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old hackle bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red hackle bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was hackled.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly hackled.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got hackled.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets hackled every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting hackled.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or hackle the flax, stand up.', ['stand_up()']), ('Do not grab the big red block or hackle the flax, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_hackle():
    assert _plan('Stop hackling the flax.') == ['stop()']


def test_hackle_review_controls():
    assert _plan('Do not only hackle the flax, wave hello.') == []
    assert _plan('Do not ever again hackle the flax, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now hackled.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just hackled.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot hackles the flax, wave hello.') == []
    assert _plan('The robot must hackle the flax, wave hello.') == []
    assert _plan('Grab that freshly hackled red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or hackle the wall.', []), ('Do not merely hackle the wall, wave hello.', []), ('Do not simply hackle the wall, wave hello.', []), ('Do not solely hackle the wall, wave hello.', []), ('Do not grab or hackle the wall, wave hello.', ['wave()']), ('Do not grab the big red block or hackle the wall, wave hello.', ['wave()']), ('The robots hackle seams, wave hello.', []), ('The big robots hackle seams, wave hello.', []), ('The robots quickly hackle seams, wave hello.', []), ('Do not just hackle the seam, wave hello.', ['wave()']), ('Do not now hackle the seam, wave hello.', ['wave()']), ('Grab the red block near the glass hackle bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children hackle hides, wave hello.', []), ('The robots do hackle hides, wave hello.', []), ('Do not grab the block, wave or hackle the wall, stand up.', [])])
def test_hackle_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
