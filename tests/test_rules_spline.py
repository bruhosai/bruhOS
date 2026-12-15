"""Spline instruction must not plan the rest and report success.

No whitelist skill can spline, so planning the rest of the instruction
would seal a successful episode for splining that never happened. The
planner must return no plan instead, while negated ("do not spline",
"without splining", coordinated "do not grab or spline"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old spline bin", "my red spline bin", "the freshly splined red block") --
and passive descriptions ("the red block that was splined", "was just
splined", "that got splined", "that is getting splined") plan exactly as
before, and stop still wins. "Do not only spline ..." stays an
instruction; "do not ever again spline ..." does not. The noun
exemption never covers a subject verb phrase ("The robot splines
the boards", "The robot must spline the boards"), while the demonstrative form
"Grab that freshly splined red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Spline the boards and wave hello.', 'Splining the boards, grab the red block.', 'Grab the red block, then spline the boards.', 'He splines the boards, wave hello.', 'Never wave, spline the boards and grab the red block.', 'Spline the boards, then stand up.'])
def test_spline_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not spline the boards, wave hello.', ['wave()']), ('Without splining the boards, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never spline the boards, wave hello.', ['wave()']), ('Do not ever spline the boards, wave hello.', ['wave()']), ('Cannot spline the boards, wave hello.', ['wave()']), ("Shouldn't spline the boards, wave hello.", ['wave()']), ('Do not quickly spline the boards, wave hello.', ['wave()']), ('Grab the red block near the spline bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red spline bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly splined red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old spline bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red spline bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was splined.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly splined.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got splined.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets splined every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting splined.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or spline the boards, stand up.', ['stand_up()']), ('Do not grab the big red block or spline the boards, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_spline():
    assert _plan('Stop splining the boards.') == ['stop()']


def test_spline_review_controls():
    assert _plan('Do not only spline the boards, wave hello.') == []
    assert _plan('Do not ever again spline the boards, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now splined.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just splined.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot splines the boards, wave hello.') == []
    assert _plan('The robot must spline the boards, wave hello.') == []
    assert _plan('Grab that freshly splined red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or spline the wall.', []), ('Do not merely spline the wall, wave hello.', []), ('Do not simply spline the wall, wave hello.', []), ('Do not grab or spline the wall, wave hello.', ['wave()']), ('Do not grab the big red block or spline the wall, wave hello.', ['wave()']), ('The robots spline seams, wave hello.', []), ('The big robots spline seams, wave hello.', []), ('The robots quickly spline seams, wave hello.', []), ('Do not just spline the seam, wave hello.', ['wave()']), ('Do not now spline the seam, wave hello.', ['wave()']), ('Grab the red block near the glass spline bin.', ['walk_toward(target=red_block)', 'grab()'])])
def test_spline_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
