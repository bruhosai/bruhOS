"""Overlock instruction must not plan the rest and report success.

No whitelist skill can overlock, so planning the rest of the instruction
would seal a successful episode for overlocking that never happened. The
planner must return no plan instead, while negated ("do not overlock",
"without overlocking", coordinated "do not grab or overlock"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old overlock bin", "my red overlock bin", "the freshly overlocked red block") --
and passive descriptions ("the red block that was overlocked", "was just
overlocked", "that got overlocked", "that is getting overlocked") plan exactly as
before, and stop still wins. "Do not only overlock ..." stays an
instruction; "do not ever again overlock ..." does not. The noun
exemption never covers a subject verb phrase ("The robot overlocks
the seam", "The robot must overlock the seam"), while the demonstrative form
"Grab that freshly overlocked red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Overlock the seam and wave hello.', 'Overlocking the seam, grab the red block.', 'Grab the red block, then overlock the seam.', 'He overlocks the seam, wave hello.', 'Never wave, overlock the seam and grab the red block.', 'Overlock the seam, then stand up.'])
def test_overlock_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not overlock the seam, wave hello.', ['wave()']), ('Without overlocking the seam, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never overlock the seam, wave hello.', ['wave()']), ('Do not ever overlock the seam, wave hello.', ['wave()']), ('Cannot overlock the seam, wave hello.', ['wave()']), ("Shouldn't overlock the seam, wave hello.", ['wave()']), ('Do not quickly overlock the seam, wave hello.', ['wave()']), ('Grab the red block near the overlock bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red overlock bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly overlocked red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old overlock bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red overlock bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was overlocked.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly overlocked.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got overlocked.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets overlocked every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting overlocked.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or overlock the seam, stand up.', ['stand_up()']), ('Do not grab the big red block or overlock the seam, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_overlock():
    assert _plan('Stop overlocking the seam.') == ['stop()']


def test_overlock_review_controls():
    assert _plan('Do not only overlock the seam, wave hello.') == []
    assert _plan('Do not ever again overlock the seam, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now overlocked.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just overlocked.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot overlocks the seam, wave hello.') == []
    assert _plan('The robot must overlock the seam, wave hello.') == []
    assert _plan('Grab that freshly overlocked red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('The robots overlock seams, wave hello.', []), ('The big robots overlock seams, wave hello.', []), ('The robots quickly overlock seams, wave hello.', []), ('Do not just overlock the seam, wave hello.', ['wave()']), ('Do not now overlock the seam, wave hello.', ['wave()']), ('Grab the red block near the glass overlock bin.', ['walk_toward(target=red_block)', 'grab()'])])
def test_overlock_plural_subject_and_just_negation_controls(text, expected):
    assert _plan(text) == expected


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or overlock the wall.', []), ('Do not merely overlock the wall, wave hello.', []), ('Do not simply overlock the wall, wave hello.', []), ('Do not grab or overlock the wall, wave hello.', ['wave()']), ('Do not grab the big red block or overlock the wall, wave hello.', ['wave()']), ('The robots overlock seams, wave hello.', []), ('The big robots overlock seams, wave hello.', []), ('The robots quickly overlock seams, wave hello.', []), ('Do not just overlock the seam, wave hello.', ['wave()']), ('Do not now overlock the seam, wave hello.', ['wave()']), ('Grab the red block near the glass overlock bin.', ['walk_toward(target=red_block)', 'grab()'])])
def test_overlock_clause_boundary_and_merely_controls(text, expected):
    assert _plan(text) == expected
