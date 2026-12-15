"""Martemper instruction must not plan the rest and report success.

No whitelist skill can martemper, so planning the rest of the instruction
would seal a successful episode for martempering that never happened. The
planner must return no plan instead, while negated ("do not martemper",
"without martempering", coordinated "do not grab or martemper"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old martemper bin", "my red martemper bin", "the freshly martempered red block") --
and passive descriptions ("the red block that was martempered", "was just
martempered", "that got martempered", "that is getting martempered") plan exactly as
before, and stop still wins. "Do not only martemper ..." stays an
instruction; "do not ever again martemper ..." does not. The noun
exemption never covers a subject verb phrase ("The robot martempers
the steel", "The robot must martemper the steel"), while the demonstrative form
"Grab that freshly martempered red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Martemper the steel and wave hello.', 'Martempering the steel, grab the red block.', 'Grab the red block, then martemper the steel.', 'He martempers the steel, wave hello.', 'Never wave, martemper the steel and grab the red block.', 'Martemper the steel, then stand up.'])
def test_martemper_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not martemper the steel, wave hello.', ['wave()']), ('Without martempering the steel, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never martemper the steel, wave hello.', ['wave()']), ('Do not ever martemper the steel, wave hello.', ['wave()']), ('Cannot martemper the steel, wave hello.', ['wave()']), ("Shouldn't martemper the steel, wave hello.", ['wave()']), ('Do not quickly martemper the steel, wave hello.', ['wave()']), ('Grab the red block near the martemper bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red martemper bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly martempered red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old martemper bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red martemper bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was martempered.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly martempered.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got martempered.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets martempered every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting martempered.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or martemper the steel, stand up.', ['stand_up()']), ('Do not grab the big red block or martemper the steel, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_martemper():
    assert _plan('Stop martempering the steel.') == ['stop()']


def test_martemper_review_controls():
    assert _plan('Do not only martemper the steel, wave hello.') == []
    assert _plan('Do not ever again martemper the steel, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now martempered.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just martempered.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot martempers the steel, wave hello.') == []
    assert _plan('The robot must martemper the steel, wave hello.') == []
    assert _plan('Grab that freshly martempered red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or martemper the wall.', []), ('Do not merely martemper the wall, wave hello.', []), ('Do not simply martemper the wall, wave hello.', []), ('Do not solely martemper the wall, wave hello.', []), ('Do not grab or martemper the wall, wave hello.', ['wave()']), ('Do not grab the big red block or martemper the wall, wave hello.', ['wave()']), ('Grab the red block, neither wave nor martemper the wall.', ['walk_toward(target=red_block)', 'grab()']), ('Refrain from martempering the wall, wave hello.', ['wave()']), ('Avoid martempering the wall, wave hello.', ['wave()']), ('Skip martempering the wall, wave hello.', ['wave()']), ('The robots in the lab martemper seams, wave hello.', []), ('The robots that work martemper seams, wave hello.', []), ('The police martemper trays, wave hello.', []), ('The alumni martemper trays, wave hello.', []), ('Do not grab the big red block near the blue box or martemper the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly martempered.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently martempered.', ['walk_toward(target=red_block)', 'grab()']), ('Martempering is slow, wave hello.', ['wave()']), ('Martemper bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('The robots martemper seams, wave hello.', []), ('The big robots martemper seams, wave hello.', []), ('The robots quickly martemper seams, wave hello.', []), ('Do not just martemper the seam, wave hello.', ['wave()']), ('Do not now martemper the seam, wave hello.', ['wave()']), ('Grab the red block near the glass martemper bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children martemper hides, wave hello.', []), ('The robots do martemper hides, wave hello.', []), ('Do not grab the block, wave or martemper the wall, stand up.', []), ('The robots often martemper seams, wave hello.', []), ('The robots together martemper seams, wave hello.', [])])
def test_martemper_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
