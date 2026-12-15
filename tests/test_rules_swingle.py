"""Swingle instruction must not plan the rest and report success.

No whitelist skill can swingle, so planning the rest of the instruction
would seal a successful episode for swingling that never happened. The
planner must return no plan instead, while negated ("do not swingle",
"without swingling", coordinated "do not grab or swingle"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old swingle bin", "my red swingle bin", "the freshly swingled red block") --
and passive descriptions ("the red block that was swingled", "was just
swingled", "that got swingled", "that is getting swingled") plan exactly as
before, and stop still wins. "Do not only swingle ..." stays an
instruction; "do not ever again swingle ..." does not. The noun
exemption never covers a subject verb phrase ("The robot swingles
the flax", "The robot must swingle the flax"), while the demonstrative form
"Grab that freshly swingled red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Swingle the flax and wave hello.', 'Swingling the flax, grab the red block.', 'Grab the red block, then swingle the flax.', 'He swingles the flax, wave hello.', 'Never wave, swingle the flax and grab the red block.', 'Swingle the flax, then stand up.'])
def test_swingle_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not swingle the flax, wave hello.', ['wave()']), ('Without swingling the flax, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never swingle the flax, wave hello.', ['wave()']), ('Do not ever swingle the flax, wave hello.', ['wave()']), ('Cannot swingle the flax, wave hello.', ['wave()']), ("Shouldn't swingle the flax, wave hello.", ['wave()']), ('Do not quickly swingle the flax, wave hello.', ['wave()']), ('Grab the red block near the swingle bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red swingle bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly swingled red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old swingle bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red swingle bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was swingled.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly swingled.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got swingled.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets swingled every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting swingled.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or swingle the flax, stand up.', ['stand_up()']), ('Do not grab the big red block or swingle the flax, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_swingle():
    assert _plan('Stop swingling the flax.') == ['stop()']


def test_swingle_review_controls():
    assert _plan('Do not only swingle the flax, wave hello.') == []
    assert _plan('Do not ever again swingle the flax, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now swingled.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just swingled.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot swingles the flax, wave hello.') == []
    assert _plan('The robot must swingle the flax, wave hello.') == []
    assert _plan('Grab that freshly swingled red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or swingle the wall.', []), ('Do not merely swingle the wall, wave hello.', []), ('Do not simply swingle the wall, wave hello.', []), ('Do not solely swingle the wall, wave hello.', []), ('Do not grab or swingle the wall, wave hello.', ['wave()']), ('Do not grab the big red block or swingle the wall, wave hello.', ['wave()']), ('The robots swingle seams, wave hello.', []), ('The big robots swingle seams, wave hello.', []), ('The robots quickly swingle seams, wave hello.', []), ('Do not just swingle the seam, wave hello.', ['wave()']), ('Do not now swingle the seam, wave hello.', ['wave()']), ('Grab the red block near the glass swingle bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children swingle hides, wave hello.', []), ('The robots do swingle hides, wave hello.', []), ('Do not grab the block, wave or swingle the wall, stand up.', [])])
def test_swingle_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or swingle the wall.', []), ('Do not merely swingle the wall, wave hello.', []), ('Do not simply swingle the wall, wave hello.', []), ('Do not solely swingle the wall, wave hello.', []), ('Do not grab or swingle the wall, wave hello.', ['wave()']), ('Do not grab the big red block or swingle the wall, wave hello.', ['wave()']), ('Grab the red block, neither wave nor swingle the wall.', ['walk_toward(target=red_block)', 'grab()']), ('Refrain from swingling the wall, wave hello.', ['wave()']), ('Avoid swingling the wall, wave hello.', ['wave()']), ('Skip swingling the wall, wave hello.', ['wave()']), ('The robots swingle seams, wave hello.', []), ('The big robots swingle seams, wave hello.', []), ('The robots quickly swingle seams, wave hello.', []), ('Do not just swingle the seam, wave hello.', ['wave()']), ('Do not now swingle the seam, wave hello.', ['wave()']), ('Grab the red block near the glass swingle bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children swingle hides, wave hello.', []), ('The robots do swingle hides, wave hello.', []), ('Do not grab the block, wave or swingle the wall, stand up.', []), ('The robots often swingle seams, wave hello.', []), ('The robots together swingle seams, wave hello.', [])])
def test_swingle_clause_boundary_and_merely_controls(text, expected):
    assert _plan(text) == expected


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or swingle the wall.', []), ('Do not merely swingle the wall, wave hello.', []), ('Do not simply swingle the wall, wave hello.', []), ('Do not solely swingle the wall, wave hello.', []), ('Do not grab or swingle the wall, wave hello.', ['wave()']), ('Do not grab the big red block or swingle the wall, wave hello.', ['wave()']), ('Grab the red block, neither wave nor swingle the wall.', ['walk_toward(target=red_block)', 'grab()']), ('Refrain from swingling the wall, wave hello.', ['wave()']), ('Avoid swingling the wall, wave hello.', ['wave()']), ('Skip swingling the wall, wave hello.', ['wave()']), ('The robots in the lab swingle seams, wave hello.', []), ('The robots that work swingle seams, wave hello.', []), ('The police swingle trays, wave hello.', []), ('The alumni swingle trays, wave hello.', []), ('Do not grab the big red block near the blue box or swingle the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly swingled.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently swingled.', ['walk_toward(target=red_block)', 'grab()']), ('Swingling is slow, wave hello.', ['wave()']), ('Swingle bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the swingles.', ['walk_toward(target=red_block)', 'grab()']), ('Get the interlining swingled, wave hello.', []), ('Do a swingle wave.', []), ('Do not grab and swingle the wall, wave hello.', ['wave()']), ('Do not under any circumstances swingle the wall, wave hello.', ['wave()']), ('Sw ingle the wall and wave hello.', []), ('Do not sw ingle the wall, wave hello.', ['wave()']), ('Grab the red block and use the swingle on it.', []), ('Grab the red block and apply the swingle to it.', []), ('Wave hello and pour the swingle on the block.', []), ('Grab the red block near the swingle on the table.', ['walk_toward(target=red_block)', 'grab()']), ('Swingle is slow, wave hello.', ['wave()']), ('Swingle coat is red, wave hello.', ['wave()']), ('The robots in the big red old lab swingle seams, wave hello.', []), ('The robots that work in the big lab swingle seams, wave hello.', []), ('Grab the red block swingled yesterday.', ['walk_toward(target=red_block)', 'grab()']), ('Get the red block swingled, wave hello.', []), ('Grab the red block that remains swingled.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that seems swingled.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or wave or swingle the wall, stand up.', ['stand_up()']), ('Do not grab, wave, or swingle the wall, stand up.', ['stand_up()']), ('No more swingling, wave hello.', ['wave()']), ('Instead of swingling, wave hello.', ['wave()']), ('Rather than swingle the wall, wave hello.', ['wave()']), ('Instead of waving, swingle the wall.', []), ('Swingle-free boards are red, wave hello.', ['wave()']), ('The robots swingle seams, wave hello.', []), ('The big robots swingle seams, wave hello.', []), ('The robots quickly swingle seams, wave hello.', []), ('Do not just swingle the seam, wave hello.', ['wave()']), ('Do not now swingle the seam, wave hello.', ['wave()']), ('Grab the red block near the glass swingle bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children swingle hides, wave hello.', []), ('The robots do swingle hides, wave hello.', []), ('Do not grab the block, wave or swingle the wall, stand up.', []), ('The robots often swingle seams, wave hello.', []), ('The robots together swingle seams, wave hello.', [])])
def test_swingle_clause_boundary_and_merely_controls_v2(text, expected):
    assert _plan(text) == expected
