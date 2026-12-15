"""Sticker instruction must not plan the rest and report success.

No whitelist skill can sticker, so planning the rest of the instruction
would seal a successful episode for stickering that never happened. The
planner must return no plan instead, while negated ("do not sticker",
"without stickering", coordinated "do not grab or sticker"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old sticker bin", "my red sticker bin", "the freshly stickered red block") --
and passive descriptions ("the red block that was stickered", "was just
stickered", "that got stickered", "that is getting stickered") plan exactly as
before, and stop still wins. "Do not only sticker ..." stays an
instruction; "do not ever again sticker ..." does not. The noun
exemption never covers a subject verb phrase ("The robot stickers
the lumber", "The robot must sticker the lumber"), while the demonstrative form
"Grab that freshly stickered red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Sticker the lumber and wave hello.', 'Stickering the lumber, grab the red block.', 'Grab the red block, then sticker the lumber.', 'He stickers the lumber, wave hello.', 'Never wave, sticker the lumber and grab the red block.', 'Sticker the lumber, then stand up.'])
def test_sticker_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not sticker the lumber, wave hello.', ['wave()']), ('Without stickering the lumber, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never sticker the lumber, wave hello.', ['wave()']), ('Do not ever sticker the lumber, wave hello.', ['wave()']), ('Cannot sticker the lumber, wave hello.', ['wave()']), ("Shouldn't sticker the lumber, wave hello.", ['wave()']), ('Do not quickly sticker the lumber, wave hello.', ['wave()']), ('Grab the red block near the sticker bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red sticker bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly stickered red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old sticker bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red sticker bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was stickered.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly stickered.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got stickered.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets stickered every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting stickered.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or sticker the lumber, stand up.', ['stand_up()']), ('Do not grab the big red block or sticker the lumber, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_sticker():
    assert _plan('Stop stickering the lumber.') == ['stop()']


def test_sticker_review_controls():
    assert _plan('Do not only sticker the lumber, wave hello.') == []
    assert _plan('Do not ever again sticker the lumber, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now stickered.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just stickered.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot stickers the lumber, wave hello.') == []
    assert _plan('The robot must sticker the lumber, wave hello.') == []
    assert _plan('Grab that freshly stickered red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or sticker the wall.', []), ('Do not merely sticker the wall, wave hello.', []), ('Do not simply sticker the wall, wave hello.', []), ('Do not solely sticker the wall, wave hello.', []), ('Do not grab or sticker the wall, wave hello.', ['wave()']), ('Do not grab the big red block or sticker the wall, wave hello.', ['wave()']), ('Grab the red block, neither wave nor sticker the wall.', ['walk_toward(target=red_block)', 'grab()']), ('Refrain from stickering the wall, wave hello.', ['wave()']), ('Avoid stickering the wall, wave hello.', ['wave()']), ('Skip stickering the wall, wave hello.', ['wave()']), ('The robots in the lab sticker seams, wave hello.', []), ('The robots that work sticker seams, wave hello.', []), ('The police sticker trays, wave hello.', []), ('The alumni sticker trays, wave hello.', []), ('Do not grab the big red block near the blue box or sticker the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly stickered.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently stickered.', ['walk_toward(target=red_block)', 'grab()']), ('Stickering is slow, wave hello.', ['wave()']), ('Sticker bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the stickers.', ['walk_toward(target=red_block)', 'grab()']), ('Get the interlining stickered, wave hello.', []), ('Do a sticker wave.', []), ('Do not grab and sticker the wall, wave hello.', ['wave()']), ('Do not under any circumstances sticker the wall, wave hello.', ['wave()']), ('St icker the wall and wave hello.', []), ('Do not st icker the wall, wave hello.', ['wave()']), ('Grab the red block and use the sticker on it.', []), ('Grab the red block and apply the sticker to it.', []), ('Wave hello and pour the sticker on the block.', []), ('Grab the red block near the sticker on the table.', ['walk_toward(target=red_block)', 'grab()']), ('The robots sticker seams, wave hello.', []), ('The big robots sticker seams, wave hello.', []), ('The robots quickly sticker seams, wave hello.', []), ('Do not just sticker the seam, wave hello.', ['wave()']), ('Do not now sticker the seam, wave hello.', ['wave()']), ('Grab the red block near the glass sticker bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children sticker hides, wave hello.', []), ('The robots do sticker hides, wave hello.', []), ('Do not grab the block, wave or sticker the wall, stand up.', []), ('The robots often sticker seams, wave hello.', []), ('The robots together sticker seams, wave hello.', [])])
def test_sticker_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or sticker the wall.', []), ('Do not merely sticker the wall, wave hello.', []), ('Do not simply sticker the wall, wave hello.', []), ('Do not solely sticker the wall, wave hello.', []), ('Do not grab or sticker the wall, wave hello.', ['wave()']), ('Do not grab the big red block or sticker the wall, wave hello.', ['wave()']), ('Grab the red block, neither wave nor sticker the wall.', ['walk_toward(target=red_block)', 'grab()']), ('Refrain from stickering the wall, wave hello.', ['wave()']), ('Avoid stickering the wall, wave hello.', ['wave()']), ('Skip stickering the wall, wave hello.', ['wave()']), ('The robots in the lab sticker seams, wave hello.', []), ('The robots that work sticker seams, wave hello.', []), ('The police sticker trays, wave hello.', []), ('The alumni sticker trays, wave hello.', []), ('Do not grab the big red block near the blue box or sticker the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly stickered.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently stickered.', ['walk_toward(target=red_block)', 'grab()']), ('Stickering is slow, wave hello.', ['wave()']), ('Sticker bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the stickers.', ['walk_toward(target=red_block)', 'grab()']), ('Get the interlining stickered, wave hello.', []), ('Do a sticker wave.', []), ('Do not grab and sticker the wall, wave hello.', ['wave()']), ('Do not under any circumstances sticker the wall, wave hello.', ['wave()']), ('St icker the wall and wave hello.', []), ('Do not st icker the wall, wave hello.', ['wave()']), ('Grab the red block and use the sticker on it.', []), ('Grab the red block and apply the sticker to it.', []), ('Wave hello and pour the sticker on the block.', []), ('Grab the red block near the sticker on the table.', ['walk_toward(target=red_block)', 'grab()']), ('Sticker is slow, wave hello.', ['wave()']), ('Sticker coat is red, wave hello.', ['wave()']), ('The robots in the big red old lab sticker seams, wave hello.', []), ('The robots that work in the big lab sticker seams, wave hello.', []), ('Grab the red block stickered yesterday.', ['walk_toward(target=red_block)', 'grab()']), ('Get the red block stickered, wave hello.', []), ('Grab the red block that remains stickered.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that seems stickered.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or wave or sticker the wall, stand up.', ['stand_up()']), ('Do not grab, wave, or sticker the wall, stand up.', ['stand_up()']), ('No more stickering, wave hello.', ['wave()']), ('Instead of stickering, wave hello.', ['wave()']), ('Rather than sticker the wall, wave hello.', ['wave()']), ('Instead of waving, sticker the wall.', []), ('Sticker-free boards are red, wave hello.', ['wave()']), ('The robots sticker seams, wave hello.', []), ('The big robots sticker seams, wave hello.', []), ('The robots quickly sticker seams, wave hello.', []), ('Do not just sticker the seam, wave hello.', ['wave()']), ('Do not now sticker the seam, wave hello.', ['wave()']), ('Grab the red block near the glass sticker bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children sticker hides, wave hello.', []), ('The robots do sticker hides, wave hello.', []), ('Do not grab the block, wave or sticker the wall, stand up.', []), ('The robots often sticker seams, wave hello.', []), ('The robots together sticker seams, wave hello.', [])])
def test_sticker_clause_boundary_and_merely_controls(text, expected):
    assert _plan(text) == expected
