"""Topstitch instruction must not plan the rest and report success.

No whitelist skill can topstitch, so planning the rest of the instruction
would seal a successful episode for topstitching that never happened. The
planner must return no plan instead, while negated ("do not topstitch",
"without topstitching", coordinated "do not grab or topstitch"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old topstitch bin", "my red topstitch bin", "the freshly topstitched red block") --
and passive descriptions ("the red block that was topstitched", "was just
topstitched", "that got topstitched", "that is getting topstitched") plan exactly as
before, and stop still wins. "Do not only topstitch ..." stays an
instruction; "do not ever again topstitch ..." does not. The noun
exemption never covers a subject verb phrase ("The robot topstitches
the seam", "The robot must topstitch the seam"), while the demonstrative form
"Grab that freshly topstitched red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Topstitch the seam and wave hello.', 'Topstitching the seam, grab the red block.', 'Grab the red block, then topstitch the seam.', 'He topstitches the seam, wave hello.', 'Never wave, topstitch the seam and grab the red block.', 'Topstitch the seam, then stand up.'])
def test_topstitch_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not topstitch the seam, wave hello.', ['wave()']), ('Without topstitching the seam, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never topstitch the seam, wave hello.', ['wave()']), ('Do not ever topstitch the seam, wave hello.', ['wave()']), ('Cannot topstitch the seam, wave hello.', ['wave()']), ("Shouldn't topstitch the seam, wave hello.", ['wave()']), ('Do not quickly topstitch the seam, wave hello.', ['wave()']), ('Grab the red block near the topstitch bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red topstitch bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly topstitched red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old topstitch bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red topstitch bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was topstitched.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly topstitched.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got topstitched.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets topstitched every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting topstitched.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or topstitch the seam, stand up.', ['stand_up()']), ('Do not grab the big red block or topstitch the seam, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_topstitch():
    assert _plan('Stop topstitching the seam.') == ['stop()']


def test_topstitch_review_controls():
    assert _plan('Do not only topstitch the seam, wave hello.') == []
    assert _plan('Do not ever again topstitch the seam, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now topstitched.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just topstitched.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot topstitches the seam, wave hello.') == []
    assert _plan('The robot must topstitch the seam, wave hello.') == []
    assert _plan('Grab that freshly topstitched red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('The robots topstitch seams, wave hello.', []), ('The big robots topstitch seams, wave hello.', []), ('The robots quickly topstitch seams, wave hello.', []), ('Do not just topstitch the seam, wave hello.', ['wave()']), ('Do not now topstitch the seam, wave hello.', ['wave()']), ('Grab the red block near the glass topstitch bin.', ['walk_toward(target=red_block)', 'grab()'])])
def test_topstitch_plural_subject_and_just_negation_controls(text, expected):
    assert _plan(text) == expected


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or topstitch the wall.', []), ('Do not merely topstitch the wall, wave hello.', []), ('Do not simply topstitch the wall, wave hello.', []), ('Do not grab or topstitch the wall, wave hello.', ['wave()']), ('Do not grab the big red block or topstitch the wall, wave hello.', ['wave()']), ('The robots topstitch seams, wave hello.', []), ('The big robots topstitch seams, wave hello.', []), ('The robots quickly topstitch seams, wave hello.', []), ('Do not just topstitch the seam, wave hello.', ['wave()']), ('Do not now topstitch the seam, wave hello.', ['wave()']), ('Grab the red block near the glass topstitch bin.', ['walk_toward(target=red_block)', 'grab()'])])
def test_topstitch_clause_boundary_and_merely_controls(text, expected):
    assert _plan(text) == expected
