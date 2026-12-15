"""Flock instruction must not plan the rest and report success.

No whitelist skill can flock, so planning the rest of the instruction
would seal a successful episode for flocking that never happened. The
planner must return no plan instead, while negated ("do not flock",
"without flocking", coordinated "do not grab or flock"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old flock bin", "my red flock bin", "the freshly flocked red block") --
and passive descriptions ("the red block that was flocked", "was just
flocked", "that got flocked", "that is getting flocked") plan exactly as
before, and stop still wins. "Do not only flock ..." stays an
instruction; "do not ever again flock ..." does not. The noun
exemption never covers a subject verb phrase ("The robot flocks
the cloth", "The robot must flock the cloth"), while the demonstrative form
"Grab that freshly flocked red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Flock the cloth and wave hello.', 'Flocking the cloth, grab the red block.', 'Grab the red block, then flock the cloth.', 'He flocks the cloth, wave hello.', 'Never wave, flock the cloth and grab the red block.', 'Flock the cloth, then stand up.'])
def test_flock_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not flock the cloth, wave hello.', ['wave()']), ('Without flocking the cloth, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never flock the cloth, wave hello.', ['wave()']), ('Do not ever flock the cloth, wave hello.', ['wave()']), ('Cannot flock the cloth, wave hello.', ['wave()']), ("Shouldn't flock the cloth, wave hello.", ['wave()']), ('Do not quickly flock the cloth, wave hello.', ['wave()']), ('Grab the red block near the flock bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red flock bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly flocked red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old flock bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red flock bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was flocked.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly flocked.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got flocked.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets flocked every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting flocked.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or flock the cloth, stand up.', ['stand_up()']), ('Do not grab the big red block or flock the cloth, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_flock():
    assert _plan('Stop flocking the cloth.') == ['stop()']


def test_flock_review_controls():
    assert _plan('Do not only flock the cloth, wave hello.') == []
    assert _plan('Do not ever again flock the cloth, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now flocked.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just flocked.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot flocks the cloth, wave hello.') == []
    assert _plan('The robot must flock the cloth, wave hello.') == []
    assert _plan('Grab that freshly flocked red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or flock the wall.', []), ('Do not merely flock the wall, wave hello.', []), ('Do not simply flock the wall, wave hello.', []), ('Do not solely flock the wall, wave hello.', []), ('Do not grab or flock the wall, wave hello.', ['wave()']), ('Do not grab the big red block or flock the wall, wave hello.', ['wave()']), ('Grab the red block, neither wave nor flock the wall.', ['walk_toward(target=red_block)', 'grab()']), ('Refrain from flocking the wall, wave hello.', ['wave()']), ('Avoid flocking the wall, wave hello.', ['wave()']), ('Skip flocking the wall, wave hello.', ['wave()']), ('The robots in the lab flock seams, wave hello.', []), ('The robots that work flock seams, wave hello.', []), ('The police flock trays, wave hello.', []), ('The alumni flock trays, wave hello.', []), ('Do not grab the big red block near the blue box or flock the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly flocked.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently flocked.', ['walk_toward(target=red_block)', 'grab()']), ('Flocking is slow, wave hello.', ['wave()']), ('Flock bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('The robots flock seams, wave hello.', []), ('The big robots flock seams, wave hello.', []), ('The robots quickly flock seams, wave hello.', []), ('Do not just flock the seam, wave hello.', ['wave()']), ('Do not now flock the seam, wave hello.', ['wave()']), ('Grab the red block near the glass flock bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children flock hides, wave hello.', []), ('The robots do flock hides, wave hello.', []), ('Do not grab the block, wave or flock the wall, stand up.', []), ('The robots often flock seams, wave hello.', []), ('The robots together flock seams, wave hello.', [])])
def test_flock_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
