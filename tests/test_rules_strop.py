"""Strop instruction must not plan the rest and report success.

No whitelist skill can strop, so planning the rest of the instruction
would seal a successful episode for stropping that never happened. The
planner must return no plan instead, while negated ("do not strop",
"without stropping", coordinated "do not grab or strop"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old strop bin", "my red strop bin", "the freshly stropped red block") --
and passive descriptions ("the red block that was stropped", "was just
stropped", "that got stropped", "that is getting stropped") plan exactly as
before, and stop still wins. "Do not only strop ..." stays an
instruction; "do not ever again strop ..." does not. The noun
exemption never covers a subject verb phrase ("The robot strops
the razor", "The robot must strop the razor"), while the demonstrative form
"Grab that freshly stropped red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Strop the razor and wave hello.', 'Stropping the razor, grab the red block.', 'Grab the red block, then strop the razor.', 'He strops the razor, wave hello.', 'Never wave, strop the razor and grab the red block.', 'Strop the razor, then stand up.'])
def test_strop_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not strop the razor, wave hello.', ['wave()']), ('Without stropping the razor, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never strop the razor, wave hello.', ['wave()']), ('Do not ever strop the razor, wave hello.', ['wave()']), ('Cannot strop the razor, wave hello.', ['wave()']), ("Shouldn't strop the razor, wave hello.", ['wave()']), ('Do not quickly strop the razor, wave hello.', ['wave()']), ('Grab the red block near the strop bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red strop bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly stropped red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old strop bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red strop bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was stropped.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly stropped.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got stropped.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets stropped every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting stropped.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or strop the razor, stand up.', ['stand_up()']), ('Do not grab the big red block or strop the razor, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_strop():
    assert _plan('Stop stropping the razor.') == ['stop()']


def test_strop_review_controls():
    assert _plan('Do not only strop the razor, wave hello.') == []
    assert _plan('Do not ever again strop the razor, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now stropped.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just stropped.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot strops the razor, wave hello.') == []
    assert _plan('The robot must strop the razor, wave hello.') == []
    assert _plan('Grab that freshly stropped red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or strop the wall.', []), ('Do not merely strop the wall, wave hello.', []), ('Do not simply strop the wall, wave hello.', []), ('Do not solely strop the wall, wave hello.', []), ('Do not grab or strop the wall, wave hello.', ['wave()']), ('Do not grab the big red block or strop the wall, wave hello.', ['wave()']), ('The robots strop seams, wave hello.', []), ('The big robots strop seams, wave hello.', []), ('The robots quickly strop seams, wave hello.', []), ('Do not just strop the seam, wave hello.', ['wave()']), ('Do not now strop the seam, wave hello.', ['wave()']), ('Grab the red block near the glass strop bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children strop hides, wave hello.', []), ('The robots do strop hides, wave hello.', []), ('Do not grab the block, wave or strop the wall, stand up.', [])])
def test_strop_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or strop the wall.', []), ('Do not merely strop the wall, wave hello.', []), ('Do not simply strop the wall, wave hello.', []), ('Do not solely strop the wall, wave hello.', []), ('Do not grab or strop the wall, wave hello.', ['wave()']), ('Do not grab the big red block or strop the wall, wave hello.', ['wave()']), ('Grab the red block, neither wave nor strop the wall.', ['walk_toward(target=red_block)', 'grab()']), ('Refrain from stropping the wall, wave hello.', ['wave()']), ('Avoid stropping the wall, wave hello.', ['wave()']), ('Skip stropping the wall, wave hello.', ['wave()']), ('The robots strop seams, wave hello.', []), ('The big robots strop seams, wave hello.', []), ('The robots quickly strop seams, wave hello.', []), ('Do not just strop the seam, wave hello.', ['wave()']), ('Do not now strop the seam, wave hello.', ['wave()']), ('Grab the red block near the glass strop bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children strop hides, wave hello.', []), ('The robots do strop hides, wave hello.', []), ('Do not grab the block, wave or strop the wall, stand up.', []), ('The robots often strop seams, wave hello.', []), ('The robots together strop seams, wave hello.', [])])
def test_strop_clause_boundary_and_merely_controls(text, expected):
    assert _plan(text) == expected


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or strop the wall.', []), ('Do not merely strop the wall, wave hello.', []), ('Do not simply strop the wall, wave hello.', []), ('Do not solely strop the wall, wave hello.', []), ('Do not grab or strop the wall, wave hello.', ['wave()']), ('Do not grab the big red block or strop the wall, wave hello.', ['wave()']), ('Grab the red block, neither wave nor strop the wall.', ['walk_toward(target=red_block)', 'grab()']), ('Refrain from stropping the wall, wave hello.', ['wave()']), ('Avoid stropping the wall, wave hello.', ['wave()']), ('Skip stropping the wall, wave hello.', ['wave()']), ('The robots in the lab strop seams, wave hello.', []), ('The robots that work strop seams, wave hello.', []), ('The police strop trays, wave hello.', []), ('The alumni strop trays, wave hello.', []), ('Do not grab the big red block near the blue box or strop the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly stropped.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently stropped.', ['walk_toward(target=red_block)', 'grab()']), ('Stropping is slow, wave hello.', ['wave()']), ('Strop bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the strops.', ['walk_toward(target=red_block)', 'grab()']), ('Get the interlining stropped, wave hello.', []), ('Do a strop wave.', []), ('Do not grab and strop the wall, wave hello.', ['wave()']), ('Do not under any circumstances strop the wall, wave hello.', ['wave()']), ('St rop the wall and wave hello.', []), ('Do not st rop the wall, wave hello.', ['wave()']), ('Grab the red block and use the strop on it.', []), ('Grab the red block and apply the strop to it.', []), ('Wave hello and pour the strop on the block.', []), ('Grab the red block near the strop on the table.', ['walk_toward(target=red_block)', 'grab()']), ('Strop is slow, wave hello.', ['wave()']), ('Strop coat is red, wave hello.', ['wave()']), ('The robots in the big red old lab strop seams, wave hello.', []), ('The robots that work in the big lab strop seams, wave hello.', []), ('Grab the red block stropped yesterday.', ['walk_toward(target=red_block)', 'grab()']), ('Get the red block stropped, wave hello.', []), ('Grab the red block that remains stropped.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that seems stropped.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or wave or strop the wall, stand up.', ['stand_up()']), ('Do not grab, wave, or strop the wall, stand up.', ['stand_up()']), ('No more stropping, wave hello.', ['wave()']), ('Instead of stropping, wave hello.', ['wave()']), ('Rather than strop the wall, wave hello.', ['wave()']), ('Instead of waving, strop the wall.', []), ('Strop-free boards are red, wave hello.', ['wave()']), ('Stropping the board is slow, wave hello.', ['wave()']), ('Stropping seams takes time, wave hello.', ['wave()']), ('Stropping the board, grab the red block.', []), ('Str-op the wall and wave hello.', []), ('Grab the red block stropped yesterday.', ['walk_toward(target=red_block)', 'grab()']), ('Get the red block stropped, wave hello.', []), ('The robots strop seams, wave hello.', []), ('The big robots strop seams, wave hello.', []), ('The robots quickly strop seams, wave hello.', []), ('Do not just strop the seam, wave hello.', ['wave()']), ('Do not now strop the seam, wave hello.', ['wave()']), ('Grab the red block near the glass strop bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children strop hides, wave hello.', []), ('The robots do strop hides, wave hello.', []), ('Do not grab the block, wave or strop the wall, stand up.', []), ('The robots often strop seams, wave hello.', []), ('The robots together strop seams, wave hello.', [])])
def test_strop_clause_boundary_and_merely_controls_v2(text, expected):
    assert _plan(text) == expected
