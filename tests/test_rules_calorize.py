"""Calorize instruction must not plan the rest and report success.

No whitelist skill can calorize, so planning the rest of the instruction
would seal a successful episode for calorizing that never happened. The
planner must return no plan instead, while negated ("do not calorize",
"without calorizing", coordinated "do not grab or calorize"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old calorize bin", "my red calorize bin", "the freshly calorized red block") --
and passive descriptions ("the red block that was calorized", "was just
calorized", "that got calorized", "that is getting calorized") plan exactly as
before, and stop still wins. "Do not only calorize ..." stays an
instruction; "do not ever again calorize ..." does not. The noun
exemption never covers a subject verb phrase ("The robot calorizes
the steel", "The robot must calorize the steel"), while the demonstrative form
"Grab that freshly calorized red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Calorize the steel and wave hello.', 'Calorizing the steel, grab the red block.', 'Grab the red block, then calorize the steel.', 'He calorizes the steel, wave hello.', 'Never wave, calorize the steel and grab the red block.', 'Calorize the steel, then stand up.'])
def test_calorize_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not calorize the steel, wave hello.', ['wave()']), ('Without calorizing the steel, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never calorize the steel, wave hello.', ['wave()']), ('Do not ever calorize the steel, wave hello.', ['wave()']), ('Cannot calorize the steel, wave hello.', ['wave()']), ("Shouldn't calorize the steel, wave hello.", ['wave()']), ('Do not quickly calorize the steel, wave hello.', ['wave()']), ('Grab the red block near the calorize bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red calorize bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly calorized red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old calorize bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red calorize bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was calorized.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly calorized.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got calorized.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets calorized every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting calorized.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or calorize the steel, stand up.', ['stand_up()']), ('Do not grab the big red block or calorize the steel, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_calorize():
    assert _plan('Stop calorizing the steel.') == ['stop()']


def test_calorize_review_controls():
    assert _plan('Do not only calorize the steel, wave hello.') == []
    assert _plan('Do not ever again calorize the steel, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now calorized.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just calorized.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot calorizes the steel, wave hello.') == []
    assert _plan('The robot must calorize the steel, wave hello.') == []
    assert _plan('Grab that freshly calorized red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or calorize the wall.', []), ('Do not merely calorize the wall, wave hello.', []), ('Do not simply calorize the wall, wave hello.', []), ('Do not solely calorize the wall, wave hello.', []), ('Do not grab or calorize the wall, wave hello.', ['wave()']), ('Do not grab the big red block or calorize the wall, wave hello.', ['wave()']), ('Grab the red block, neither wave nor calorize the wall.', ['walk_toward(target=red_block)', 'grab()']), ('Refrain from calorizing the wall, wave hello.', ['wave()']), ('Avoid calorizing the wall, wave hello.', ['wave()']), ('Skip calorizing the wall, wave hello.', ['wave()']), ('The robots in the lab calorize seams, wave hello.', []), ('The robots that work calorize seams, wave hello.', []), ('The police calorize trays, wave hello.', []), ('The alumni calorize trays, wave hello.', []), ('Do not grab the big red block near the blue box or calorize the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly calorized.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently calorized.', ['walk_toward(target=red_block)', 'grab()']), ('Calorizing is slow, wave hello.', ['wave()']), ('Calorize bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('The robots calorize seams, wave hello.', []), ('The big robots calorize seams, wave hello.', []), ('The robots quickly calorize seams, wave hello.', []), ('Do not just calorize the seam, wave hello.', ['wave()']), ('Do not now calorize the seam, wave hello.', ['wave()']), ('Grab the red block near the glass calorize bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children calorize hides, wave hello.', []), ('The robots do calorize hides, wave hello.', []), ('Do not grab the block, wave or calorize the wall, stand up.', []), ('The robots often calorize seams, wave hello.', []), ('The robots together calorize seams, wave hello.', [])])
def test_calorize_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
