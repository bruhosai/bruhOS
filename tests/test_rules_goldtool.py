"""Goldtool instruction must not plan the rest and report success.

No whitelist skill can goldtool, so planning the rest of the instruction
would seal a successful episode for goldtooling that never happened. The
planner must return no plan instead, while negated ("do not goldtool",
"without goldtooling", coordinated "do not grab or goldtool"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old goldtool bin", "my red goldtool bin", "the freshly goldtooled red block") --
and passive descriptions ("the red block that was goldtooled", "was just
goldtooled", "that got goldtooled", "that is getting goldtooled") plan exactly as
before, and stop still wins. "Do not only goldtool ..." stays an
instruction; "do not ever again goldtool ..." does not. The noun
exemption never covers a subject verb phrase ("The robot goldtools
the leather", "The robot must goldtool the leather"), while the demonstrative form
"Grab that freshly goldtooled red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Goldtool the leather and wave hello.', 'Goldtooling the leather, grab the red block.', 'Grab the red block, then goldtool the leather.', 'He goldtools the leather, wave hello.', 'Never wave, goldtool the leather and grab the red block.', 'Goldtool the leather, then stand up.'])
def test_goldtool_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not goldtool the leather, wave hello.', ['wave()']), ('Without goldtooling the leather, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never goldtool the leather, wave hello.', ['wave()']), ('Do not ever goldtool the leather, wave hello.', ['wave()']), ('Cannot goldtool the leather, wave hello.', ['wave()']), ("Shouldn't goldtool the leather, wave hello.", ['wave()']), ('Do not quickly goldtool the leather, wave hello.', ['wave()']), ('Grab the red block near the goldtool bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red goldtool bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly goldtooled red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old goldtool bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red goldtool bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was goldtooled.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly goldtooled.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got goldtooled.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets goldtooled every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting goldtooled.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or goldtool the leather, stand up.', ['stand_up()']), ('Do not grab the big red block or goldtool the leather, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_goldtool():
    assert _plan('Stop goldtooling the leather.') == ['stop()']


def test_goldtool_review_controls():
    assert _plan('Do not only goldtool the leather, wave hello.') == []
    assert _plan('Do not ever again goldtool the leather, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now goldtooled.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just goldtooled.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot goldtools the leather, wave hello.') == []
    assert _plan('The robot must goldtool the leather, wave hello.') == []
    assert _plan('Grab that freshly goldtooled red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or goldtool the wall.', []), ('Do not merely goldtool the wall, wave hello.', []), ('Do not simply goldtool the wall, wave hello.', []), ('Do not solely goldtool the wall, wave hello.', []), ('Grab the red block, neither wave nor goldtool the wall.', ['wave()']), ('Refrain from goldtooling the wall, wave hello.', ['wave()']), ('Avoid goldtooling the wall, wave hello.', ['wave()']), ('Skip goldtooling the wall, wave hello.', ['wave()']), ('The robots in the lab goldtool seams, wave hello.', []), ('The robots that work goldtool seams, wave hello.', []), ('The police goldtool trays, wave hello.', []), ('The alumni goldtool trays, wave hello.', []), ('Do not grab the big red block near the blue box or goldtool the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly goldtooled.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently goldtooled.', ['walk_toward(target=red_block)', 'grab()']), ('Goldtooling is slow, wave hello.', ['wave()']), ('Goldtool bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('The robots goldtool seams, wave hello.', []), ('The big robots goldtool seams, wave hello.', []), ('The robots quickly goldtool seams, wave hello.', []), ('Do not just goldtool the seam, wave hello.', ['wave()']), ('Do not now goldtool the seam, wave hello.', ['wave()']), ('Grab the red block near the glass goldtool bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children goldtool hides, wave hello.', []), ('The robots do goldtool hides, wave hello.', []), ('Do not grab the block, wave or goldtool the wall, stand up.', []), ('The robots often goldtool seams, wave hello.', []), ('The robots together goldtool seams, wave hello.', [])])
def test_goldtool_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
