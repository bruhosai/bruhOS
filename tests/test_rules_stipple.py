"""Stipple instruction must not plan the rest and report success.

No whitelist skill can stipple, so planning the rest of the instruction
would seal a successful episode for stippling that never happened. The
planner must return no plan instead, while negated ("do not stipple",
"without stippling", coordinated "do not grab or stipple"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old stipple bin", "my red stipple bin", "the freshly stippled red block") --
and passive descriptions ("the red block that was stippled", "was just
stippled", "that got stippled", "that is getting stippled") plan exactly as
before, and stop still wins. "Do not only stipple ..." stays an
instruction; "do not ever again stipple ..." does not. The noun
exemption never covers a subject verb phrase ("The robot stipples
the canvas", "The robot must stipple the canvas"), while the demonstrative form
"Grab that freshly stippled red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Stipple the canvas and wave hello.', 'Stippling the canvas, grab the red block.', 'Grab the red block, then stipple the canvas.', 'He stipples the canvas, wave hello.', 'Never wave, stipple the canvas and grab the red block.', 'Stipple the canvas, then stand up.'])
def test_stipple_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not stipple the canvas, wave hello.', ['wave()']), ('Without stippling the canvas, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never stipple the canvas, wave hello.', ['wave()']), ('Do not ever stipple the canvas, wave hello.', ['wave()']), ('Cannot stipple the canvas, wave hello.', ['wave()']), ("Shouldn't stipple the canvas, wave hello.", ['wave()']), ('Do not quickly stipple the canvas, wave hello.', ['wave()']), ('Grab the red block near the stipple bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red stipple bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly stippled red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old stipple bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red stipple bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was stippled.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly stippled.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got stippled.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets stippled every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting stippled.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or stipple the canvas, stand up.', ['stand_up()']), ('Do not grab the big red block or stipple the canvas, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_stipple():
    assert _plan('Stop stippling the canvas.') == ['stop()']


def test_stipple_review_controls():
    assert _plan('Do not only stipple the canvas, wave hello.') == []
    assert _plan('Do not ever again stipple the canvas, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now stippled.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just stippled.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot stipples the canvas, wave hello.') == []
    assert _plan('The robot must stipple the canvas, wave hello.') == []
    assert _plan('Grab that freshly stippled red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or stipple the wall.', []), ('Do not merely stipple the wall, wave hello.', []), ('Do not simply stipple the wall, wave hello.', []), ('Do not grab or stipple the wall, wave hello.', ['wave()']), ('Do not grab the big red block or stipple the wall, wave hello.', ['wave()']), ('The robots stipple seams, wave hello.', []), ('The big robots stipple seams, wave hello.', []), ('The robots quickly stipple seams, wave hello.', []), ('Do not just stipple the seam, wave hello.', ['wave()']), ('Do not now stipple the seam, wave hello.', ['wave()']), ('Grab the red block near the glass stipple bin.', ['walk_toward(target=red_block)', 'grab()'])])
def test_stipple_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
