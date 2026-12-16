"""Collate instruction must not plan the rest and report success.

No whitelist skill can collate, so planning the rest of the instruction
would seal a successful episode for collating that never happened. The
planner must return no plan instead, while negated ("do not collate",
"without collating", coordinated "do not grab or collate"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old collate bin", "my red collate bin", "the freshly collated red block") --
and passive descriptions ("the red block that was collated", "was just
collated", "that got collated", "that is getting collated") plan exactly as
before, and stop still wins. "Do not only collate ..." stays an
instruction; "do not ever again collate ..." does not. The noun
exemption never covers a subject verb phrase ("The robot collates
the pages", "The robot must collate the pages"), while the demonstrative form
"Grab that freshly collated red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Collate the pages and wave hello.', 'Collating the pages, grab the red block.', 'Grab the red block, then collate the pages.', 'He collates the pages, wave hello.', 'Never wave, collate the pages and grab the red block.', 'Collate the pages, then stand up.'])
def test_collate_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not collate the pages, wave hello.', ['wave()']), ('Without collating the pages, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never collate the pages, wave hello.', ['wave()']), ('Do not ever collate the pages, wave hello.', ['wave()']), ('Cannot collate the pages, wave hello.', ['wave()']), ("Shouldn't collate the pages, wave hello.", ['wave()']), ('Do not quickly collate the pages, wave hello.', ['wave()']), ('Grab the red block near the collate bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red collate bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly collated red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old collate bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red collate bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was collated.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly collated.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got collated.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets collated every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting collated.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or collate the pages, stand up.', ['stand_up()']), ('Do not grab the big red block or collate the pages, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_collate():
    assert _plan('Stop collating the pages.') == ['stop()']


def test_collate_review_controls():
    assert _plan('Do not only collate the pages, wave hello.') == []
    assert _plan('Do not ever again collate the pages, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now collated.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just collated.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot collates the pages, wave hello.') == []
    assert _plan('The robot must collate the pages, wave hello.') == []
    assert _plan('Grab that freshly collated red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or collate the wall.', []), ('Do not merely collate the wall, wave hello.', []), ('Do not simply collate the wall, wave hello.', []), ('Do not grab or collate the wall, wave hello.', ['wave()']), ('Do not grab the big red block or collate the wall, wave hello.', ['wave()']), ('The robots collate seams, wave hello.', []), ('The big robots collate seams, wave hello.', []), ('The robots quickly collate seams, wave hello.', []), ('Do not just collate the seam, wave hello.', ['wave()']), ('Do not now collate the seam, wave hello.', ['wave()']), ('Grab the red block near the glass collate bin.', ['walk_toward(target=red_block)', 'grab()'])])
def test_collate_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
