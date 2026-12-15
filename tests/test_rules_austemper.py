"""Austemper instruction must not plan the rest and report success.

No whitelist skill can austemper, so planning the rest of the instruction
would seal a successful episode for austempering that never happened. The
planner must return no plan instead, while negated ("do not austemper",
"without austempering", coordinated "do not grab or austemper"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old austemper bin", "my red austemper bin", "the freshly austempered red block") --
and passive descriptions ("the red block that was austempered", "was just
austempered", "that got austempered", "that is getting austempered") plan exactly as
before, and stop still wins. "Do not only austemper ..." stays an
instruction; "do not ever again austemper ..." does not. The noun
exemption never covers a subject verb phrase ("The robot austempers
the steel", "The robot must austemper the steel"), while the demonstrative form
"Grab that freshly austempered red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Austemper the steel and wave hello.', 'Austempering the steel, grab the red block.', 'Grab the red block, then austemper the steel.', 'He austempers the steel, wave hello.', 'Never wave, austemper the steel and grab the red block.', 'Austemper the steel, then stand up.'])
def test_austemper_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not austemper the steel, wave hello.', ['wave()']), ('Without austempering the steel, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never austemper the steel, wave hello.', ['wave()']), ('Do not ever austemper the steel, wave hello.', ['wave()']), ('Cannot austemper the steel, wave hello.', ['wave()']), ("Shouldn't austemper the steel, wave hello.", ['wave()']), ('Do not quickly austemper the steel, wave hello.', ['wave()']), ('Grab the red block near the austemper bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red austemper bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly austempered red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old austemper bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red austemper bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was austempered.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly austempered.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got austempered.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets austempered every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting austempered.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or austemper the steel, stand up.', ['stand_up()']), ('Do not grab the big red block or austemper the steel, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_austemper():
    assert _plan('Stop austempering the steel.') == ['stop()']


def test_austemper_review_controls():
    assert _plan('Do not only austemper the steel, wave hello.') == []
    assert _plan('Do not ever again austemper the steel, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now austempered.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just austempered.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot austempers the steel, wave hello.') == []
    assert _plan('The robot must austemper the steel, wave hello.') == []
    assert _plan('Grab that freshly austempered red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or austemper the wall.', []), ('Do not merely austemper the wall, wave hello.', []), ('Do not simply austemper the wall, wave hello.', []), ('Do not solely austemper the wall, wave hello.', []), ('Do not grab or austemper the wall, wave hello.', ['wave()']), ('Do not grab the big red block or austemper the wall, wave hello.', ['wave()']), ('Grab the red block, neither wave nor austemper the wall.', ['walk_toward(target=red_block)', 'grab()']), ('Refrain from austempering the wall, wave hello.', ['wave()']), ('Avoid austempering the wall, wave hello.', ['wave()']), ('Skip austempering the wall, wave hello.', ['wave()']), ('The robots austemper seams, wave hello.', []), ('The big robots austemper seams, wave hello.', []), ('The robots quickly austemper seams, wave hello.', []), ('Do not just austemper the seam, wave hello.', ['wave()']), ('Do not now austemper the seam, wave hello.', ['wave()']), ('Grab the red block near the glass austemper bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children austemper hides, wave hello.', []), ('The robots do austemper hides, wave hello.', []), ('Do not grab the block, wave or austemper the wall, stand up.', [])])
def test_austemper_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or austemper the wall.', []), ('Do not merely austemper the wall, wave hello.', []), ('Do not simply austemper the wall, wave hello.', []), ('Do not solely austemper the wall, wave hello.', []), ('Do not grab or austemper the wall, wave hello.', ['wave()']), ('Do not grab the big red block or austemper the wall, wave hello.', ['wave()']), ('Grab the red block, neither wave nor austemper the wall.', ['walk_toward(target=red_block)', 'grab()']), ('Refrain from austempering the wall, wave hello.', ['wave()']), ('Avoid austempering the wall, wave hello.', ['wave()']), ('Skip austempering the wall, wave hello.', ['wave()']), ('The robots in the lab austemper seams, wave hello.', []), ('The robots that work austemper seams, wave hello.', []), ('The police austemper trays, wave hello.', []), ('The alumni austemper trays, wave hello.', []), ('Do not grab the big red block near the blue box or austemper the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly austempered.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently austempered.', ['walk_toward(target=red_block)', 'grab()']), ('Austempering is slow, wave hello.', ['wave()']), ('Austemper bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('The robots austemper seams, wave hello.', []), ('The big robots austemper seams, wave hello.', []), ('The robots quickly austemper seams, wave hello.', []), ('Do not just austemper the seam, wave hello.', ['wave()']), ('Do not now austemper the seam, wave hello.', ['wave()']), ('Grab the red block near the glass austemper bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children austemper hides, wave hello.', []), ('The robots do austemper hides, wave hello.', []), ('Do not grab the block, wave or austemper the wall, stand up.', []), ('The robots often austemper seams, wave hello.', []), ('The robots together austemper seams, wave hello.', [])])
def test_austemper_clause_boundary_and_merely_controls(text, expected):
    assert _plan(text) == expected
