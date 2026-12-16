"""Assay instruction must not plan the rest and report success.

No whitelist skill can assay, so planning the rest of the instruction
would seal a successful episode for assaying that never happened. The
planner must return no plan instead, while negated ("do not assay",
"without assaying", coordinated "do not grab or assay"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old assay bin", "my red assay bin", "the freshly assayed red block") --
and passive descriptions ("the red block that was assayed", "was just
assayed", "that got assayed", "that is getting assayed") plan exactly as
before, and stop still wins. "Do not only assay ..." stays an
instruction; "do not ever again assay ..." does not. The noun
exemption never covers a subject verb phrase ("The robot assays
the ore", "The robot must assay the ore"), while the demonstrative form
"Grab that freshly assayed red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Assay the ore and wave hello.', 'Assaying the ore, grab the red block.', 'Grab the red block, then assay the ore.', 'He assays the ore, wave hello.', 'Never wave, assay the ore and grab the red block.', 'Assay the ore, then stand up.'])
def test_assay_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not assay the ore, wave hello.', ['wave()']), ('Without assaying the ore, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never assay the ore, wave hello.', ['wave()']), ('Do not ever assay the ore, wave hello.', ['wave()']), ('Cannot assay the ore, wave hello.', ['wave()']), ("Shouldn't assay the ore, wave hello.", ['wave()']), ('Do not quickly assay the ore, wave hello.', ['wave()']), ('Grab the red block near the assay bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red assay bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly assayed red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old assay bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red assay bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was assayed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly assayed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got assayed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets assayed every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting assayed.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or assay the ore, stand up.', ['stand_up()']), ('Do not grab the big red block or assay the ore, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_assay():
    assert _plan('Stop assaying the ore.') == ['stop()']


def test_assay_review_controls():
    assert _plan('Do not only assay the ore, wave hello.') == []
    assert _plan('Do not ever again assay the ore, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now assayed.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just assayed.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot assays the ore, wave hello.') == []
    assert _plan('The robot must assay the ore, wave hello.') == []
    assert _plan('Grab that freshly assayed red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or assay the wall.', []), ('Do not merely assay the wall, wave hello.', []), ('Do not simply assay the wall, wave hello.', []), ('Do not grab or assay the wall, wave hello.', ['wave()']), ('Do not grab the big red block or assay the wall, wave hello.', ['wave()']), ('The robots assay seams, wave hello.', []), ('The big robots assay seams, wave hello.', []), ('The robots quickly assay seams, wave hello.', []), ('Do not just assay the seam, wave hello.', ['wave()']), ('Do not now assay the seam, wave hello.', ['wave()']), ('Grab the red block near the glass assay bin.', ['walk_toward(target=red_block)', 'grab()'])])
def test_assay_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
