"""Watermark instruction must not plan the rest and report success.

No whitelist skill can watermark, so planning the rest of the instruction
would seal a successful episode for watermarking that never happened. The
planner must return no plan instead, while negated ("do not watermark",
"without watermarking", coordinated "do not grab or watermark"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old watermark bin", "my red watermark bin", "the freshly watermarked red block") --
and passive descriptions ("the red block that was watermarked", "was just
watermarked", "that got watermarked", "that is getting watermarked") plan exactly as
before, and stop still wins. "Do not only watermark ..." stays an
instruction; "do not ever again watermark ..." does not. The noun
exemption never covers a subject verb phrase ("The robot watermarks
the paper", "The robot must watermark the paper"), while the demonstrative form
"Grab that freshly watermarked red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Watermark the paper and wave hello.', 'Watermarking the paper, grab the red block.', 'Grab the red block, then watermark the paper.', 'He watermarks the paper, wave hello.', 'Never wave, watermark the paper and grab the red block.', 'Watermark the paper, then stand up.'])
def test_watermark_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not watermark the paper, wave hello.', ['wave()']), ('Without watermarking the paper, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never watermark the paper, wave hello.', ['wave()']), ('Do not ever watermark the paper, wave hello.', ['wave()']), ('Cannot watermark the paper, wave hello.', ['wave()']), ("Shouldn't watermark the paper, wave hello.", ['wave()']), ('Do not quickly watermark the paper, wave hello.', ['wave()']), ('Grab the red block near the watermark bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red watermark bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly watermarked red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old watermark bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red watermark bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was watermarked.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly watermarked.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got watermarked.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets watermarked every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting watermarked.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or watermark the paper, stand up.', ['stand_up()']), ('Do not grab the big red block or watermark the paper, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_watermark():
    assert _plan('Stop watermarking the paper.') == ['stop()']


def test_watermark_review_controls():
    assert _plan('Do not only watermark the paper, wave hello.') == []
    assert _plan('Do not ever again watermark the paper, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now watermarked.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just watermarked.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot watermarks the paper, wave hello.') == []
    assert _plan('The robot must watermark the paper, wave hello.') == []
    assert _plan('Grab that freshly watermarked red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or watermark the wall.', []), ('Do not merely watermark the wall, wave hello.', []), ('Do not simply watermark the wall, wave hello.', []), ('Do not solely watermark the wall, wave hello.', []), ('Do not grab or watermark the wall, wave hello.', ['wave()']), ('Do not grab the big red block or watermark the wall, wave hello.', ['wave()']), ('The robots watermark seams, wave hello.', []), ('The big robots watermark seams, wave hello.', []), ('The robots quickly watermark seams, wave hello.', []), ('Do not just watermark the seam, wave hello.', ['wave()']), ('Do not now watermark the seam, wave hello.', ['wave()']), ('Grab the red block near the glass watermark bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children watermark hides, wave hello.', []), ('The robots do watermark hides, wave hello.', []), ('Do not grab the block, wave or watermark the wall, stand up.', [])])
def test_watermark_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or watermark the wall.', []), ('Do not merely watermark the wall, wave hello.', []), ('Do not simply watermark the wall, wave hello.', []), ('Do not solely watermark the wall, wave hello.', []), ('Do not grab or watermark the wall, wave hello.', ['wave()']), ('Do not grab the big red block or watermark the wall, wave hello.', ['wave()']), ('Grab the red block, neither wave nor watermark the wall.', ['walk_toward(target=red_block)', 'grab()']), ('Refrain from watermarking the wall, wave hello.', ['wave()']), ('Avoid watermarking the wall, wave hello.', ['wave()']), ('Skip watermarking the wall, wave hello.', ['wave()']), ('The robots watermark seams, wave hello.', []), ('The big robots watermark seams, wave hello.', []), ('The robots quickly watermark seams, wave hello.', []), ('Do not just watermark the seam, wave hello.', ['wave()']), ('Do not now watermark the seam, wave hello.', ['wave()']), ('Grab the red block near the glass watermark bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children watermark hides, wave hello.', []), ('The robots do watermark hides, wave hello.', []), ('Do not grab the block, wave or watermark the wall, stand up.', []), ('The robots often watermark seams, wave hello.', []), ('The robots together watermark seams, wave hello.', [])])
def test_watermark_clause_boundary_and_merely_controls(text, expected):
    assert _plan(text) == expected


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or watermark the wall.', []), ('Do not merely watermark the wall, wave hello.', []), ('Do not simply watermark the wall, wave hello.', []), ('Do not solely watermark the wall, wave hello.', []), ('Do not grab or watermark the wall, wave hello.', ['wave()']), ('Do not grab the big red block or watermark the wall, wave hello.', ['wave()']), ('Grab the red block, neither wave nor watermark the wall.', ['walk_toward(target=red_block)', 'grab()']), ('Refrain from watermarking the wall, wave hello.', ['wave()']), ('Avoid watermarking the wall, wave hello.', ['wave()']), ('Skip watermarking the wall, wave hello.', ['wave()']), ('The robots in the lab watermark seams, wave hello.', []), ('The robots that work watermark seams, wave hello.', []), ('The police watermark trays, wave hello.', []), ('The alumni watermark trays, wave hello.', []), ('Do not grab the big red block near the blue box or watermark the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly watermarked.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently watermarked.', ['walk_toward(target=red_block)', 'grab()']), ('Watermarking is slow, wave hello.', ['wave()']), ('Watermark bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the watermarks.', ['walk_toward(target=red_block)', 'grab()']), ('Get the interlining watermarked, wave hello.', []), ('Do a watermark wave.', []), ('Do not grab and watermark the wall, wave hello.', ['wave()']), ('Do not under any circumstances watermark the wall, wave hello.', ['wave()']), ('Wa termark the wall and wave hello.', []), ('Do not wa termark the wall, wave hello.', ['wave()']), ('Grab the red block and use the watermark on it.', []), ('Grab the red block and apply the watermark to it.', []), ('Wave hello and pour the watermark on the block.', []), ('Grab the red block near the watermark on the table.', ['walk_toward(target=red_block)', 'grab()']), ('Watermark is slow, wave hello.', ['wave()']), ('Watermark coat is red, wave hello.', ['wave()']), ('The robots in the big red old lab watermark seams, wave hello.', []), ('The robots that work in the big lab watermark seams, wave hello.', []), ('Grab the red block watermarked yesterday.', ['walk_toward(target=red_block)', 'grab()']), ('Get the red block watermarked, wave hello.', []), ('Grab the red block that remains watermarked.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that seems watermarked.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or wave or watermark the wall, stand up.', ['stand_up()']), ('Do not grab, wave, or watermark the wall, stand up.', ['stand_up()']), ('No more watermarking, wave hello.', ['wave()']), ('Instead of watermarking, wave hello.', ['wave()']), ('Rather than watermark the wall, wave hello.', ['wave()']), ('Instead of waving, watermark the wall.', []), ('Watermark-free boards are red, wave hello.', ['wave()']), ('Watermarking the board is slow, wave hello.', ['wave()']), ('Watermarking seams takes time, wave hello.', ['wave()']), ('Watermarking the board, grab the red block.', []), ('Wat-ermark the wall and wave hello.', []), ('Grab the red block watermarked yesterday.', ['walk_toward(target=red_block)', 'grab()']), ('Get the red block watermarked, wave hello.', []), ('The robots watermark seams, wave hello.', []), ('The big robots watermark seams, wave hello.', []), ('The robots quickly watermark seams, wave hello.', []), ('Do not just watermark the seam, wave hello.', ['wave()']), ('Do not now watermark the seam, wave hello.', ['wave()']), ('Grab the red block near the glass watermark bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children watermark hides, wave hello.', []), ('The robots do watermark hides, wave hello.', []), ('Do not grab the block, wave or watermark the wall, stand up.', []), ('The robots often watermark seams, wave hello.', []), ('The robots together watermark seams, wave hello.', [])])
def test_watermark_clause_boundary_and_merely_controls_v2(text, expected):
    assert _plan(text) == expected
