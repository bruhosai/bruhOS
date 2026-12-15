"""Serigraph instruction must not plan the rest and report success.

No whitelist skill can serigraph, so planning the rest of the instruction
would seal a successful episode for serigraphing that never happened. The
planner must return no plan instead, while negated ("do not serigraph",
"without serigraphing", coordinated "do not grab or serigraph"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old serigraph bin", "my red serigraph bin", "the freshly serigraphed red block") --
and passive descriptions ("the red block that was serigraphed", "was just
serigraphed", "that got serigraphed", "that is getting serigraphed") plan exactly as
before, and stop still wins. "Do not only serigraph ..." stays an
instruction; "do not ever again serigraph ..." does not. The noun
exemption never covers a subject verb phrase ("The robot serigraphs
the cloth", "The robot must serigraph the cloth"), while the demonstrative form
"Grab that freshly serigraphed red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Serigraph the cloth and wave hello.', 'Serigraphing the cloth, grab the red block.', 'Grab the red block, then serigraph the cloth.', 'He serigraphs the cloth, wave hello.', 'Never wave, serigraph the cloth and grab the red block.', 'Serigraph the cloth, then stand up.'])
def test_serigraph_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not serigraph the cloth, wave hello.', ['wave()']), ('Without serigraphing the cloth, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never serigraph the cloth, wave hello.', ['wave()']), ('Do not ever serigraph the cloth, wave hello.', ['wave()']), ('Cannot serigraph the cloth, wave hello.', ['wave()']), ("Shouldn't serigraph the cloth, wave hello.", ['wave()']), ('Do not quickly serigraph the cloth, wave hello.', ['wave()']), ('Grab the red block near the serigraph bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red serigraph bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly serigraphed red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old serigraph bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red serigraph bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was serigraphed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly serigraphed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got serigraphed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets serigraphed every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting serigraphed.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or serigraph the cloth, stand up.', ['stand_up()']), ('Do not grab the big red block or serigraph the cloth, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_serigraph():
    assert _plan('Stop serigraphing the cloth.') == ['stop()']


def test_serigraph_review_controls():
    assert _plan('Do not only serigraph the cloth, wave hello.') == []
    assert _plan('Do not ever again serigraph the cloth, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now serigraphed.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just serigraphed.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot serigraphs the cloth, wave hello.') == []
    assert _plan('The robot must serigraph the cloth, wave hello.') == []
    assert _plan('Grab that freshly serigraphed red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or serigraph the wall.', []), ('Do not merely serigraph the wall, wave hello.', []), ('Do not simply serigraph the wall, wave hello.', []), ('Do not solely serigraph the wall, wave hello.', []), ('Grab the red block, neither wave nor serigraph the wall.', ['wave()']), ('Refrain from serigraphing the wall, wave hello.', ['wave()']), ('Avoid serigraphing the wall, wave hello.', ['wave()']), ('Skip serigraphing the wall, wave hello.', ['wave()']), ('The robots in the lab serigraph seams, wave hello.', []), ('The robots that work serigraph seams, wave hello.', []), ('The police serigraph trays, wave hello.', []), ('The alumni serigraph trays, wave hello.', []), ('Do not grab the big red block near the blue box or serigraph the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly serigraphed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently serigraphed.', ['walk_toward(target=red_block)', 'grab()']), ('Serigraphing is slow, wave hello.', ['wave()']), ('Serigraph bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('The robots serigraph seams, wave hello.', []), ('The big robots serigraph seams, wave hello.', []), ('The robots quickly serigraph seams, wave hello.', []), ('Do not just serigraph the seam, wave hello.', ['wave()']), ('Do not now serigraph the seam, wave hello.', ['wave()']), ('Grab the red block near the glass serigraph bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children serigraph hides, wave hello.', []), ('The robots do serigraph hides, wave hello.', []), ('Do not grab the block, wave or serigraph the wall, stand up.', []), ('The robots often serigraph seams, wave hello.', []), ('The robots together serigraph seams, wave hello.', [])])
def test_serigraph_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
