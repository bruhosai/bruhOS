"""Blindtool instruction must not plan the rest and report success.

No whitelist skill can blindtool, so planning the rest of the instruction
would seal a successful episode for blindtooling that never happened. The
planner must return no plan instead, while negated ("do not blindtool",
"without blindtooling", coordinated "do not grab or blindtool"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old blindtool bin", "my red blindtool bin", "the freshly blindtooled red block") --
and passive descriptions ("the red block that was blindtooled", "was just
blindtooled", "that got blindtooled", "that is getting blindtooled") plan exactly as
before, and stop still wins. "Do not only blindtool ..." stays an
instruction; "do not ever again blindtool ..." does not. The noun
exemption never covers a subject verb phrase ("The robot blindtools
the leather", "The robot must blindtool the leather"), while the demonstrative form
"Grab that freshly blindtooled red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Blindtool the leather and wave hello.', 'Blindtooling the leather, grab the red block.', 'Grab the red block, then blindtool the leather.', 'He blindtools the leather, wave hello.', 'Never wave, blindtool the leather and grab the red block.', 'Blindtool the leather, then stand up.'])
def test_blindtool_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not blindtool the leather, wave hello.', ['wave()']), ('Without blindtooling the leather, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never blindtool the leather, wave hello.', ['wave()']), ('Do not ever blindtool the leather, wave hello.', ['wave()']), ('Cannot blindtool the leather, wave hello.', ['wave()']), ("Shouldn't blindtool the leather, wave hello.", ['wave()']), ('Do not quickly blindtool the leather, wave hello.', ['wave()']), ('Grab the red block near the blindtool bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red blindtool bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly blindtooled red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old blindtool bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red blindtool bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was blindtooled.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly blindtooled.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got blindtooled.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets blindtooled every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting blindtooled.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or blindtool the leather, stand up.', ['stand_up()']), ('Do not grab the big red block or blindtool the leather, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_blindtool():
    assert _plan('Stop blindtooling the leather.') == ['stop()']


def test_blindtool_review_controls():
    assert _plan('Do not only blindtool the leather, wave hello.') == []
    assert _plan('Do not ever again blindtool the leather, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now blindtooled.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just blindtooled.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot blindtools the leather, wave hello.') == []
    assert _plan('The robot must blindtool the leather, wave hello.') == []
    assert _plan('Grab that freshly blindtooled red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or blindtool the wall.', []), ('Do not merely blindtool the wall, wave hello.', []), ('Do not simply blindtool the wall, wave hello.', []), ('Do not solely blindtool the wall, wave hello.', []), ('Grab the red block, neither wave nor blindtool the wall.', ['wave()']), ('Refrain from blindtooling the wall, wave hello.', ['wave()']), ('Avoid blindtooling the wall, wave hello.', ['wave()']), ('Skip blindtooling the wall, wave hello.', ['wave()']), ('The robots in the lab blindtool seams, wave hello.', []), ('The robots that work blindtool seams, wave hello.', []), ('The police blindtool trays, wave hello.', []), ('The alumni blindtool trays, wave hello.', []), ('Do not grab the big red block near the blue box or blindtool the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly blindtooled.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently blindtooled.', ['walk_toward(target=red_block)', 'grab()']), ('Blindtooling is slow, wave hello.', ['wave()']), ('Blindtool bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('The robots blindtool seams, wave hello.', []), ('The big robots blindtool seams, wave hello.', []), ('The robots quickly blindtool seams, wave hello.', []), ('Do not just blindtool the seam, wave hello.', ['wave()']), ('Do not now blindtool the seam, wave hello.', ['wave()']), ('Grab the red block near the glass blindtool bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children blindtool hides, wave hello.', []), ('The robots do blindtool hides, wave hello.', []), ('Do not grab the block, wave or blindtool the wall, stand up.', []), ('The robots often blindtool seams, wave hello.', []), ('The robots together blindtool seams, wave hello.', [])])
def test_blindtool_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
