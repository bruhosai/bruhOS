"""Flatlock instruction must not plan the rest and report success.

No whitelist skill can flatlock, so planning the rest of the instruction
would seal a successful episode for flatlocking that never happened. The
planner must return no plan instead, while negated ("do not flatlock",
"without flatlocking", coordinated "do not grab or flatlock"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old flatlock bin", "my red flatlock bin", "the freshly flatlocked red block") --
and passive descriptions ("the red block that was flatlocked", "was just
flatlocked", "that got flatlocked", "that is getting flatlocked") plan exactly as
before, and stop still wins. "Do not only flatlock ..." stays an
instruction; "do not ever again flatlock ..." does not. The noun
exemption never covers a subject verb phrase ("The robot flatlocks
the seam", "The robot must flatlock the seam"), while the demonstrative form
"Grab that freshly flatlocked red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Flatlock the seam and wave hello.', 'Flatlocking the seam, grab the red block.', 'Grab the red block, then flatlock the seam.', 'He flatlocks the seam, wave hello.', 'Never wave, flatlock the seam and grab the red block.', 'Flatlock the seam, then stand up.'])
def test_flatlock_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not flatlock the seam, wave hello.', ['wave()']), ('Without flatlocking the seam, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never flatlock the seam, wave hello.', ['wave()']), ('Do not ever flatlock the seam, wave hello.', ['wave()']), ('Cannot flatlock the seam, wave hello.', ['wave()']), ("Shouldn't flatlock the seam, wave hello.", ['wave()']), ('Do not quickly flatlock the seam, wave hello.', ['wave()']), ('Grab the red block near the flatlock bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red flatlock bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly flatlocked red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old flatlock bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red flatlock bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was flatlocked.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly flatlocked.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got flatlocked.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets flatlocked every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting flatlocked.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or flatlock the seam, stand up.', ['stand_up()']), ('Do not grab the big red block or flatlock the seam, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_flatlock():
    assert _plan('Stop flatlocking the seam.') == ['stop()']


def test_flatlock_review_controls():
    assert _plan('Do not only flatlock the seam, wave hello.') == []
    assert _plan('Do not ever again flatlock the seam, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now flatlocked.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just flatlocked.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot flatlocks the seam, wave hello.') == []
    assert _plan('The robot must flatlock the seam, wave hello.') == []
    assert _plan('Grab that freshly flatlocked red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or flatlock the wall.', []), ('Do not merely flatlock the wall, wave hello.', []), ('Do not simply flatlock the wall, wave hello.', []), ('Do not solely flatlock the wall, wave hello.', []), ('Do not grab or flatlock the wall, wave hello.', ['wave()']), ('Do not grab the big red block or flatlock the wall, wave hello.', ['wave()']), ('Grab the red block, neither wave nor flatlock the wall.', ['walk_toward(target=red_block)', 'grab()']), ('Refrain from flatlocking the wall, wave hello.', ['wave()']), ('Avoid flatlocking the wall, wave hello.', ['wave()']), ('Skip flatlocking the wall, wave hello.', ['wave()']), ('The robots in the lab flatlock seams, wave hello.', []), ('The robots that work flatlock seams, wave hello.', []), ('The police flatlock trays, wave hello.', []), ('The alumni flatlock trays, wave hello.', []), ('Do not grab the big red block near the blue box or flatlock the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly flatlocked.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently flatlocked.', ['walk_toward(target=red_block)', 'grab()']), ('Flatlocking is slow, wave hello.', ['wave()']), ('Flatlock bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the flatlocks.', ['walk_toward(target=red_block)', 'grab()']), ('Get the interlining flatlocked, wave hello.', []), ('Do a flatlock wave.', []), ('Do not grab and flatlock the wall, wave hello.', ['wave()']), ('Do not under any circumstances flatlock the wall, wave hello.', ['wave()']), ('Fl atlock the wall and wave hello.', []), ('Do not fl atlock the wall, wave hello.', ['wave()']), ('The robots flatlock seams, wave hello.', []), ('The big robots flatlock seams, wave hello.', []), ('The robots quickly flatlock seams, wave hello.', []), ('Do not just flatlock the seam, wave hello.', ['wave()']), ('Do not now flatlock the seam, wave hello.', ['wave()']), ('Grab the red block near the glass flatlock bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children flatlock hides, wave hello.', []), ('The robots do flatlock hides, wave hello.', []), ('Do not grab the block, wave or flatlock the wall, stand up.', []), ('The robots often flatlock seams, wave hello.', []), ('The robots together flatlock seams, wave hello.', [])])
def test_flatlock_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
