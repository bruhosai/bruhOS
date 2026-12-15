"""Crosshatch instruction must not plan the rest and report success.

No whitelist skill can crosshatch, so planning the rest of the instruction
would seal a successful episode for crosshatching that never happened. The
planner must return no plan instead, while negated ("do not crosshatch",
"without crosshatching", coordinated "do not grab or crosshatch"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old crosshatch bin", "my red crosshatch bin", "the freshly crosshatched red block") --
and passive descriptions ("the red block that was crosshatched", "was just
crosshatched", "that got crosshatched", "that is getting crosshatched") plan exactly as
before, and stop still wins. "Do not only crosshatch ..." stays an
instruction; "do not ever again crosshatch ..." does not. The noun
exemption never covers a subject verb phrase ("The robot crosshatches
the drawing", "The robot must crosshatch the drawing"), while the demonstrative form
"Grab that freshly crosshatched red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Crosshatch the drawing and wave hello.', 'Crosshatching the drawing, grab the red block.', 'Grab the red block, then crosshatch the drawing.', 'He crosshatches the drawing, wave hello.', 'Never wave, crosshatch the drawing and grab the red block.', 'Crosshatch the drawing, then stand up.'])
def test_crosshatch_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not crosshatch the drawing, wave hello.', ['wave()']), ('Without crosshatching the drawing, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never crosshatch the drawing, wave hello.', ['wave()']), ('Do not ever crosshatch the drawing, wave hello.', ['wave()']), ('Cannot crosshatch the drawing, wave hello.', ['wave()']), ("Shouldn't crosshatch the drawing, wave hello.", ['wave()']), ('Do not quickly crosshatch the drawing, wave hello.', ['wave()']), ('Grab the red block near the crosshatch bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red crosshatch bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly crosshatched red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old crosshatch bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red crosshatch bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was crosshatched.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly crosshatched.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got crosshatched.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets crosshatched every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting crosshatched.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or crosshatch the drawing, stand up.', ['stand_up()']), ('Do not grab the big red block or crosshatch the drawing, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_crosshatch():
    assert _plan('Stop crosshatching the drawing.') == ['stop()']


def test_crosshatch_review_controls():
    assert _plan('Do not only crosshatch the drawing, wave hello.') == []
    assert _plan('Do not ever again crosshatch the drawing, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now crosshatched.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just crosshatched.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot crosshatches the drawing, wave hello.') == []
    assert _plan('The robot must crosshatch the drawing, wave hello.') == []
    assert _plan('Grab that freshly crosshatched red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or crosshatch the wall.', []), ('Do not merely crosshatch the wall, wave hello.', []), ('Do not simply crosshatch the wall, wave hello.', []), ('Do not grab or crosshatch the wall, wave hello.', ['wave()']), ('Do not grab the big red block or crosshatch the wall, wave hello.', ['wave()']), ('The robots crosshatch seams, wave hello.', []), ('The big robots crosshatch seams, wave hello.', []), ('The robots quickly crosshatch seams, wave hello.', []), ('Do not just crosshatch the seam, wave hello.', ['wave()']), ('Do not now crosshatch the seam, wave hello.', ['wave()']), ('Grab the red block near the glass crosshatch bin.', ['walk_toward(target=red_block)', 'grab()'])])
def test_crosshatch_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
