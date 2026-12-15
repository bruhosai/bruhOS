"""Tanning instruction must not plan the rest and report success.

No whitelist skill can tanning, so planning the rest of the instruction
would seal a successful episode for tanninging that never happened. The
planner must return no plan instead, while negated ("do not tanning",
"without tanninging", coordinated "do not grab or tanning"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old tanning bin", "my red tanning bin", "the freshly tanninged red block") --
and passive descriptions ("the red block that was tanninged", "was just
tanninged", "that got tanninged", "that is getting tanninged") plan exactly as
before, and stop still wins. "Do not only tanning ..." stays an
instruction; "do not ever again tanning ..." does not. The noun
exemption never covers a subject verb phrase ("The robot tannings
the hide", "The robot must tanning the hide"), while the demonstrative form
"Grab that freshly tanninged red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Tanning the hide and wave hello.', 'Tanninging the hide, grab the red block.', 'Grab the red block, then tanning the hide.', 'He tannings the hide, wave hello.', 'Never wave, tanning the hide and grab the red block.', 'Tanning the hide, then stand up.'])
def test_tanning_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not tanning the hide, wave hello.', ['wave()']), ('Without tanninging the hide, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never tanning the hide, wave hello.', ['wave()']), ('Do not ever tanning the hide, wave hello.', ['wave()']), ('Cannot tanning the hide, wave hello.', ['wave()']), ("Shouldn't tanning the hide, wave hello.", ['wave()']), ('Do not quickly tanning the hide, wave hello.', ['wave()']), ('Grab the red block near the tanning bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red tanning bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly tanninged red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old tanning bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red tanning bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was tanninged.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly tanninged.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got tanninged.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets tanninged every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting tanninged.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or tanning the hide, stand up.', ['stand_up()']), ('Do not grab the big red block or tanning the hide, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_tanning():
    assert _plan('Stop tanninging the hide.') == ['stop()']


def test_tanning_review_controls():
    assert _plan('Do not only tanning the hide, wave hello.') == []
    assert _plan('Do not ever again tanning the hide, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now tanninged.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just tanninged.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot tannings the hide, wave hello.') == []
    assert _plan('The robot must tanning the hide, wave hello.') == []
    assert _plan('Grab that freshly tanninged red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or tanning the wall.', []), ('Do not merely tanning the wall, wave hello.', []), ('Do not simply tanning the wall, wave hello.', []), ('Do not solely tanning the wall, wave hello.', []), ('Grab the red block, neither wave nor tanning the wall.', ['wave()']), ('Refrain from tanninging the wall, wave hello.', ['wave()']), ('Avoid tanninging the wall, wave hello.', ['wave()']), ('Skip tanninging the wall, wave hello.', ['wave()']), ('The robots in the lab tanning seams, wave hello.', []), ('The robots that work tanning seams, wave hello.', []), ('The police tanning trays, wave hello.', []), ('The alumni tanning trays, wave hello.', []), ('Do not grab the big red block near the blue box or tanning the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly tanninged.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently tanninged.', ['walk_toward(target=red_block)', 'grab()']), ('Tanninging is slow, wave hello.', ['wave()']), ('Tanning bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('The robots tanning seams, wave hello.', []), ('The big robots tanning seams, wave hello.', []), ('The robots quickly tanning seams, wave hello.', []), ('Do not just tanning the seam, wave hello.', ['wave()']), ('Do not now tanning the seam, wave hello.', ['wave()']), ('Grab the red block near the glass tanning bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children tanning hides, wave hello.', []), ('The robots do tanning hides, wave hello.', []), ('Do not grab the block, wave or tanning the wall, stand up.', []), ('The robots often tanning seams, wave hello.', []), ('The robots together tanning seams, wave hello.', []), ('Grab the red block near the tannings.', ['walk_toward(target=red_block)', 'grab()']), ('Get the interlining tanninged, wave hello.', []), ('Do a tanning wave.', []), ('Do not grab and tanning the wall, wave hello.', ['wave()']), ('Do not under any circumstances tanning the wall, wave hello.', ['wave()']), ('Ta nning the wall and wave hello.', []), ('Do not ta nning the wall, wave hello.', ['wave()']), ('Grab the red block and use the tanning on it.', []), ('Grab the red block and apply the tanning to it.', []), ('Wave hello and pour the tanning on the block.', []), ('Grab the red block near the tanning on the table.', ['walk_toward(target=red_block)', 'grab()']), ('Tanning is slow, wave hello.', ['wave()']), ('Tanning coat is red, wave hello.', ['wave()']), ('The robots in the big red old lab tanning seams, wave hello.', []), ('The robots that work in the big lab tanning seams, wave hello.', []), ('Grab the red block tanninged yesterday.', ['walk_toward(target=red_block)', 'grab()']), ('Get the red block tanninged, wave hello.', []), ('Grab the red block that remains tanninged.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that seems tanninged.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or wave or tanning the wall, stand up.', ['stand_up()']), ('Do not grab, wave, or tanning the wall, stand up.', ['stand_up()']), ('No more tanninging, wave hello.', ['wave()']), ('Instead of tanninging, wave hello.', ['wave()']), ('Rather than tanning the wall, wave hello.', ['wave()']), ('Instead of waving, tanning the wall.', []), ('Tanning-free boards are red, wave hello.', ['wave()']), ('Tanninging the board is slow, wave hello.', ['wave()']), ('Tanninging seams takes time, wave hello.', ['wave()']), ('Tanninging the board, grab the red block.', []), ('Tan-ning the wall and wave hello.', []), ('Do a tanning.', []), ('Make a tanning.', []), ('Perform a tanning.', []), ('Give it a tanning.', []), ('Do a tanning on the seam, wave hello.', []), ('Do a quick tanning, wave hello.', []), ('Do not do a tanning, wave hello.', ['wave()']), ('Never give it a tanning, wave hello.', ['wave()']), ('Grab the tanning bin.', ['walk_toward(target=box)', 'grab()']), ('Make a tanning bin, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('The robot tanning pots, wave hello.', []), ('The robot tanning cloth, wave hello.', []), ('The big robot tanning pots, wave hello.', []), ('It tanning pots, wave hello.', []), ('The red tanning pots are red, wave hello.', ['wave()']), ('The tanning pots are red, wave hello.', ['wave()']), ('The robot tanning bin is red, wave hello.', ['wave()']), ('Do not grab or wave hello or tanning the wall, stand up.', ['stand_up()']), ('Do not grab or kick the ball or tanning the wall, stand up.', ['stand_up()']), ('Do not grab, wave hello, or tanning the wall, stand up.', ['stand_up()']), ('Do not grab, kick the ball, or tanning the wall, stand up.', ['stand_up()']), ('Do not grab or wave hello, tanning the wall.', [])])
def test_tanning_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
