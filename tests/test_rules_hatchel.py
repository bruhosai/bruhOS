"""Hatchel instruction must not plan the rest and report success.

No whitelist skill can hatchel, so planning the rest of the instruction
would seal a successful episode for hatcheling that never happened. The
planner must return no plan instead, while negated ("do not hatchel",
"without hatcheling", coordinated "do not grab or hatchel"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old hatchel bin", "my red hatchel bin", "the freshly hatcheled red block") --
and passive descriptions ("the red block that was hatcheled", "was just
hatcheled", "that got hatcheled", "that is getting hatcheled") plan exactly as
before, and stop still wins. "Do not only hatchel ..." stays an
instruction; "do not ever again hatchel ..." does not. The noun
exemption never covers a subject verb phrase ("The robot hatchels
the flax", "The robot must hatchel the flax"), while the demonstrative form
"Grab that freshly hatcheled red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Hatchel the flax and wave hello.', 'Hatcheling the flax, grab the red block.', 'Grab the red block, then hatchel the flax.', 'He hatchels the flax, wave hello.', 'Never wave, hatchel the flax and grab the red block.', 'Hatchel the flax, then stand up.'])
def test_hatchel_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not hatchel the flax, wave hello.', ['wave()']), ('Without hatcheling the flax, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never hatchel the flax, wave hello.', ['wave()']), ('Do not ever hatchel the flax, wave hello.', ['wave()']), ('Cannot hatchel the flax, wave hello.', ['wave()']), ("Shouldn't hatchel the flax, wave hello.", ['wave()']), ('Do not quickly hatchel the flax, wave hello.', ['wave()']), ('Grab the red block near the hatchel bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red hatchel bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly hatcheled red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old hatchel bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red hatchel bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was hatcheled.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly hatcheled.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got hatcheled.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets hatcheled every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting hatcheled.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or hatchel the flax, stand up.', ['stand_up()']), ('Do not grab the big red block or hatchel the flax, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_hatchel():
    assert _plan('Stop hatcheling the flax.') == ['stop()']


def test_hatchel_review_controls():
    assert _plan('Do not only hatchel the flax, wave hello.') == []
    assert _plan('Do not ever again hatchel the flax, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now hatcheled.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just hatcheled.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot hatchels the flax, wave hello.') == []
    assert _plan('The robot must hatchel the flax, wave hello.') == []
    assert _plan('Grab that freshly hatcheled red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or hatchel the wall.', []), ('Do not merely hatchel the wall, wave hello.', []), ('Do not simply hatchel the wall, wave hello.', []), ('Do not solely hatchel the wall, wave hello.', []), ('Do not grab or hatchel the wall, wave hello.', ['wave()']), ('Do not grab the big red block or hatchel the wall, wave hello.', ['wave()']), ('The robots hatchel seams, wave hello.', []), ('The big robots hatchel seams, wave hello.', []), ('The robots quickly hatchel seams, wave hello.', []), ('Do not just hatchel the seam, wave hello.', ['wave()']), ('Do not now hatchel the seam, wave hello.', ['wave()']), ('Grab the red block near the glass hatchel bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children hatchel hides, wave hello.', []), ('The robots do hatchel hides, wave hello.', []), ('Do not grab the block, wave or hatchel the wall, stand up.', [])])
def test_hatchel_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or hatchel the wall.', []), ('Do not merely hatchel the wall, wave hello.', []), ('Do not simply hatchel the wall, wave hello.', []), ('Do not solely hatchel the wall, wave hello.', []), ('Do not grab or hatchel the wall, wave hello.', ['wave()']), ('Do not grab the big red block or hatchel the wall, wave hello.', ['wave()']), ('Grab the red block, neither wave nor hatchel the wall.', ['walk_toward(target=red_block)', 'grab()']), ('Refrain from hatcheling the wall, wave hello.', ['wave()']), ('Avoid hatcheling the wall, wave hello.', ['wave()']), ('Skip hatcheling the wall, wave hello.', ['wave()']), ('The robots hatchel seams, wave hello.', []), ('The big robots hatchel seams, wave hello.', []), ('The robots quickly hatchel seams, wave hello.', []), ('Do not just hatchel the seam, wave hello.', ['wave()']), ('Do not now hatchel the seam, wave hello.', ['wave()']), ('Grab the red block near the glass hatchel bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children hatchel hides, wave hello.', []), ('The robots do hatchel hides, wave hello.', []), ('Do not grab the block, wave or hatchel the wall, stand up.', []), ('The robots often hatchel seams, wave hello.', []), ('The robots together hatchel seams, wave hello.', [])])
def test_hatchel_clause_boundary_and_merely_controls(text, expected):
    assert _plan(text) == expected


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or hatchel the wall.', []), ('Do not merely hatchel the wall, wave hello.', []), ('Do not simply hatchel the wall, wave hello.', []), ('Do not solely hatchel the wall, wave hello.', []), ('Do not grab or hatchel the wall, wave hello.', ['wave()']), ('Do not grab the big red block or hatchel the wall, wave hello.', ['wave()']), ('Grab the red block, neither wave nor hatchel the wall.', ['walk_toward(target=red_block)', 'grab()']), ('Refrain from hatcheling the wall, wave hello.', ['wave()']), ('Avoid hatcheling the wall, wave hello.', ['wave()']), ('Skip hatcheling the wall, wave hello.', ['wave()']), ('The robots in the lab hatchel seams, wave hello.', []), ('The robots that work hatchel seams, wave hello.', []), ('The police hatchel trays, wave hello.', []), ('The alumni hatchel trays, wave hello.', []), ('Do not grab the big red block near the blue box or hatchel the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly hatcheled.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently hatcheled.', ['walk_toward(target=red_block)', 'grab()']), ('Hatcheling is slow, wave hello.', ['wave()']), ('Hatchel bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the hatchels.', ['walk_toward(target=red_block)', 'grab()']), ('Get the interlining hatcheled, wave hello.', []), ('Do a hatchel wave.', []), ('Do not grab and hatchel the wall, wave hello.', ['wave()']), ('Do not under any circumstances hatchel the wall, wave hello.', ['wave()']), ('Ha tchel the wall and wave hello.', []), ('Do not ha tchel the wall, wave hello.', ['wave()']), ('Grab the red block and use the hatchel on it.', []), ('Grab the red block and apply the hatchel to it.', []), ('Wave hello and pour the hatchel on the block.', []), ('Grab the red block near the hatchel on the table.', ['walk_toward(target=red_block)', 'grab()']), ('Hatchel is slow, wave hello.', ['wave()']), ('Hatchel coat is red, wave hello.', ['wave()']), ('The robots in the big red old lab hatchel seams, wave hello.', []), ('The robots that work in the big lab hatchel seams, wave hello.', []), ('Grab the red block hatcheled yesterday.', ['walk_toward(target=red_block)', 'grab()']), ('Get the red block hatcheled, wave hello.', []), ('Grab the red block that remains hatcheled.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that seems hatcheled.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or wave or hatchel the wall, stand up.', ['stand_up()']), ('Do not grab, wave, or hatchel the wall, stand up.', ['stand_up()']), ('No more hatcheling, wave hello.', ['wave()']), ('Instead of hatcheling, wave hello.', ['wave()']), ('Rather than hatchel the wall, wave hello.', ['wave()']), ('Instead of waving, hatchel the wall.', []), ('Hatchel-free boards are red, wave hello.', ['wave()']), ('Hatchelling the wall, wave hello.', []), ('Grab the red block that was hatchelled.', ['walk_toward(target=red_block)', 'grab()']), ('The robots hatchel seams, wave hello.', []), ('The big robots hatchel seams, wave hello.', []), ('The robots quickly hatchel seams, wave hello.', []), ('Do not just hatchel the seam, wave hello.', ['wave()']), ('Do not now hatchel the seam, wave hello.', ['wave()']), ('Grab the red block near the glass hatchel bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children hatchel hides, wave hello.', []), ('The robots do hatchel hides, wave hello.', []), ('Do not grab the block, wave or hatchel the wall, stand up.', []), ('The robots often hatchel seams, wave hello.', []), ('The robots together hatchel seams, wave hello.', [])])
def test_hatchel_clause_boundary_and_merely_controls_v2(text, expected):
    assert _plan(text) == expected
