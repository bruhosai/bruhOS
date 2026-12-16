"""Vulcanize instruction must not plan the rest and report success.

No whitelist skill can vulcanize, so planning the rest of the instruction
would seal a successful episode for vulcanizing that never happened. The
planner must return no plan instead, while negated ("do not vulcanize",
"without vulcanizing", coordinated "do not grab or vulcanize"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old vulcanize bin", "my red vulcanize bin", "the freshly vulcanized red block") --
and passive descriptions ("the red block that was vulcanized", "was just
vulcanized", "that got vulcanized", "that is getting vulcanized") plan exactly as
before, and stop still wins. "Do not only vulcanize ..." stays an
instruction; "do not ever again vulcanize ..." does not. The noun
exemption never covers a subject verb phrase ("The robot vulcanizes
the rubber", "The robot must vulcanize the rubber"), while the demonstrative form
"Grab that freshly vulcanized red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Vulcanize the rubber and wave hello.', 'Vulcanizing the rubber, grab the red block.', 'Grab the red block, then vulcanize the rubber.', 'He vulcanizes the rubber, wave hello.', 'Never wave, vulcanize the rubber and grab the red block.', 'Vulcanize the rubber, then stand up.'])
def test_vulcanize_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not vulcanize the rubber, wave hello.', ['wave()']), ('Without vulcanizing the rubber, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never vulcanize the rubber, wave hello.', ['wave()']), ('Do not ever vulcanize the rubber, wave hello.', ['wave()']), ('Cannot vulcanize the rubber, wave hello.', ['wave()']), ("Shouldn't vulcanize the rubber, wave hello.", ['wave()']), ('Do not quickly vulcanize the rubber, wave hello.', ['wave()']), ('Grab the red block near the vulcanize bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red vulcanize bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly vulcanized red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old vulcanize bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red vulcanize bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was vulcanized.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly vulcanized.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got vulcanized.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets vulcanized every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting vulcanized.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or vulcanize the rubber, stand up.', ['stand_up()']), ('Do not grab the big red block or vulcanize the rubber, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_vulcanize():
    assert _plan('Stop vulcanizing the rubber.') == ['stop()']


def test_vulcanize_review_controls():
    assert _plan('Do not only vulcanize the rubber, wave hello.') == []
    assert _plan('Do not ever again vulcanize the rubber, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now vulcanized.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just vulcanized.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot vulcanizes the rubber, wave hello.') == []
    assert _plan('The robot must vulcanize the rubber, wave hello.') == []
    assert _plan('Grab that freshly vulcanized red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or vulcanize the wall.', []), ('Do not merely vulcanize the wall, wave hello.', []), ('Do not simply vulcanize the wall, wave hello.', []), ('Do not grab or vulcanize the wall, wave hello.', ['wave()']), ('Do not grab the big red block or vulcanize the wall, wave hello.', ['wave()']), ('The robots vulcanize seams, wave hello.', []), ('The big robots vulcanize seams, wave hello.', []), ('The robots quickly vulcanize seams, wave hello.', []), ('Do not just vulcanize the seam, wave hello.', ['wave()']), ('Do not now vulcanize the seam, wave hello.', ['wave()']), ('Grab the red block near the glass vulcanize bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children vulcanize hides, wave hello.', []), ('The robots do vulcanize hides, wave hello.', []), ('Do not grab the block, wave or vulcanize the wall, stand up.', [])])
def test_vulcanize_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
