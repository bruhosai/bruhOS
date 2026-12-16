"""Proofread instruction must not plan the rest and report success.

No whitelist skill can proofread, so planning the rest of the instruction
would seal a successful episode for proofreading that never happened. The
planner must return no plan instead, while negated ("do not proofread",
"without proofreading", coordinated "do not grab or proofread"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old proofread bin", "my red proofread bin", "the freshly proofread red block") --
and passive descriptions ("the red block that was proofread", "was just
proofread", "that got proofread", "that is getting proofread") plan exactly as
before, and stop still wins. "Do not only proofread ..." stays an
instruction; "do not ever again proofread ..." does not. The noun
exemption never covers a subject verb phrase ("The robot proofreads
the manuscript", "The robot must proofread the manuscript"), while the demonstrative form
"Grab that freshly proofread red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Proofread the manuscript and wave hello.', 'Proofreading the manuscript, grab the red block.', 'Grab the red block, then proofread the manuscript.', 'He proofreads the manuscript, wave hello.', 'Never wave, proofread the manuscript and grab the red block.', 'Proofread the manuscript, then stand up.'])
def test_proofread_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not proofread the manuscript, wave hello.', ['wave()']), ('Without proofreading the manuscript, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never proofread the manuscript, wave hello.', ['wave()']), ('Do not ever proofread the manuscript, wave hello.', ['wave()']), ('Cannot proofread the manuscript, wave hello.', ['wave()']), ("Shouldn't proofread the manuscript, wave hello.", ['wave()']), ('Do not quickly proofread the manuscript, wave hello.', ['wave()']), ('Grab the red block near the proofread bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red proofread bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly proofread red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old proofread bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red proofread bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was proofread.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly proofread.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got proofread.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets proofread every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting proofread.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or proofread the manuscript, stand up.', ['stand_up()']), ('Do not grab the big red block or proofread the manuscript, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_proofread():
    assert _plan('Stop proofreading the manuscript.') == ['stop()']


def test_proofread_review_controls():
    assert _plan('Do not only proofread the manuscript, wave hello.') == []
    assert _plan('Do not ever again proofread the manuscript, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now proofread.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just proofread.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot proofreads the manuscript, wave hello.') == []
    assert _plan('The robot must proofread the manuscript, wave hello.') == []
    assert _plan('Grab that freshly proofread red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or proofread the wall.', []), ('Do not merely proofread the wall, wave hello.', []), ('Do not simply proofread the wall, wave hello.', []), ('Do not grab or proofread the wall, wave hello.', ['wave()']), ('Do not grab the big red block or proofread the wall, wave hello.', ['wave()']), ('The robots proofread seams, wave hello.', []), ('The big robots proofread seams, wave hello.', []), ('The robots quickly proofread seams, wave hello.', []), ('Do not just proofread the seam, wave hello.', ['wave()']), ('Do not now proofread the seam, wave hello.', ['wave()']), ('Grab the red block near the glass proofread bin.', ['walk_toward(target=red_block)', 'grab()'])])
def test_proofread_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
