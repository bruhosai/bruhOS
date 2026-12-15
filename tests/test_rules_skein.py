"""Skein instruction must not plan the rest and report success.

No whitelist skill can skein, so planning the rest of the instruction
would seal a successful episode for skeining that never happened. The
planner must return no plan instead, while negated ("do not skein",
"without skeining", coordinated "do not grab or skein"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old skein bin", "my red skein bin", "the freshly skeined red block") --
and passive descriptions ("the red block that was skeined", "was just
skeined", "that got skeined", "that is getting skeined") plan exactly as
before, and stop still wins. "Do not only skein ..." stays an
instruction; "do not ever again skein ..." does not. The noun
exemption never covers a subject verb phrase ("The robot skeins
the yarn", "The robot must skein the yarn"), while the demonstrative form
"Grab that freshly skeined red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Skein the yarn and wave hello.', 'Skeining the yarn, grab the red block.', 'Grab the red block, then skein the yarn.', 'He skeins the yarn, wave hello.', 'Never wave, skein the yarn and grab the red block.', 'Skein the yarn, then stand up.'])
def test_skein_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not skein the yarn, wave hello.', ['wave()']), ('Without skeining the yarn, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never skein the yarn, wave hello.', ['wave()']), ('Do not ever skein the yarn, wave hello.', ['wave()']), ('Cannot skein the yarn, wave hello.', ['wave()']), ("Shouldn't skein the yarn, wave hello.", ['wave()']), ('Do not quickly skein the yarn, wave hello.', ['wave()']), ('Grab the red block near the skein bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red skein bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly skeined red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old skein bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red skein bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was skeined.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly skeined.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got skeined.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets skeined every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting skeined.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or skein the yarn, stand up.', ['stand_up()']), ('Do not grab the big red block or skein the yarn, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_skein():
    assert _plan('Stop skeining the yarn.') == ['stop()']


def test_skein_review_controls():
    assert _plan('Do not only skein the yarn, wave hello.') == []
    assert _plan('Do not ever again skein the yarn, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now skeined.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just skeined.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot skeins the yarn, wave hello.') == []
    assert _plan('The robot must skein the yarn, wave hello.') == []
    assert _plan('Grab that freshly skeined red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or skein the wall.', []), ('Do not merely skein the wall, wave hello.', []), ('Do not simply skein the wall, wave hello.', []), ('Do not solely skein the wall, wave hello.', []), ('Do not grab or skein the wall, wave hello.', ['wave()']), ('Do not grab the big red block or skein the wall, wave hello.', ['wave()']), ('Grab the red block, neither wave nor skein the wall.', ['walk_toward(target=red_block)', 'grab()']), ('Refrain from skeining the wall, wave hello.', ['wave()']), ('Avoid skeining the wall, wave hello.', ['wave()']), ('Skip skeining the wall, wave hello.', ['wave()']), ('The robots in the lab skein seams, wave hello.', []), ('The robots that work skein seams, wave hello.', []), ('The police skein trays, wave hello.', []), ('The alumni skein trays, wave hello.', []), ('Do not grab the big red block near the blue box or skein the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly skeined.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently skeined.', ['walk_toward(target=red_block)', 'grab()']), ('Skeining is slow, wave hello.', ['wave()']), ('Skein bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('The robots skein seams, wave hello.', []), ('The big robots skein seams, wave hello.', []), ('The robots quickly skein seams, wave hello.', []), ('Do not just skein the seam, wave hello.', ['wave()']), ('Do not now skein the seam, wave hello.', ['wave()']), ('Grab the red block near the glass skein bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children skein hides, wave hello.', []), ('The robots do skein hides, wave hello.', []), ('Do not grab the block, wave or skein the wall, stand up.', []), ('The robots often skein seams, wave hello.', []), ('The robots together skein seams, wave hello.', [])])
def test_skein_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
