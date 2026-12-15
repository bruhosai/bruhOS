"""Harl instruction must not plan the rest and report success.

No whitelist skill can harl, so planning the rest of the instruction
would seal a successful episode for harling that never happened. The
planner must return no plan instead, while negated ("do not harl",
"without harling", coordinated "do not grab or harl"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old harl bin", "my red harl bin", "the freshly harled red block") --
and passive descriptions ("the red block that was harled", "was just
harled", "that got harled", "that is getting harled") plan exactly as
before, and stop still wins. "Do not only harl ..." stays an
instruction; "do not ever again harl ..." does not. The noun
exemption never covers a subject verb phrase ("The robot harls
the wall", "The robot must harl the wall"), while the demonstrative form
"Grab that freshly harled red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Harl the wall and wave hello.', 'Harling the wall, grab the red block.', 'Grab the red block, then harl the wall.', 'He harls the wall, wave hello.', 'Never wave, harl the wall and grab the red block.', 'Harl the wall, then stand up.'])
def test_harl_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not harl the wall, wave hello.', ['wave()']), ('Without harling the wall, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never harl the wall, wave hello.', ['wave()']), ('Do not ever harl the wall, wave hello.', ['wave()']), ('Cannot harl the wall, wave hello.', ['wave()']), ("Shouldn't harl the wall, wave hello.", ['wave()']), ('Do not quickly harl the wall, wave hello.', ['wave()']), ('Grab the red block near the harl bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red harl bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly harled red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old harl bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red harl bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was harled.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly harled.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got harled.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets harled every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting harled.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or harl the wall, stand up.', ['stand_up()']), ('Do not grab the big red block or harl the wall, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_harl():
    assert _plan('Stop harling the wall.') == ['stop()']


def test_harl_review_controls():
    assert _plan('Do not only harl the wall, wave hello.') == []
    assert _plan('Do not ever again harl the wall, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now harled.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just harled.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot harls the wall, wave hello.') == []
    assert _plan('The robot must harl the wall, wave hello.') == []
    assert _plan('Grab that freshly harled red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or harl the wall.', []), ('Do not merely harl the wall, wave hello.', []), ('Do not simply harl the wall, wave hello.', []), ('Do not solely harl the wall, wave hello.', []), ('Grab the red block, neither wave nor harl the wall.', ['wave()']), ('Refrain from harling the wall, wave hello.', ['wave()']), ('Avoid harling the wall, wave hello.', ['wave()']), ('Skip harling the wall, wave hello.', ['wave()']), ('The robots in the lab harl seams, wave hello.', []), ('The robots that work harl seams, wave hello.', []), ('The police harl trays, wave hello.', []), ('The alumni harl trays, wave hello.', []), ('Do not grab the big red block near the blue box or harl the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly harled.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently harled.', ['walk_toward(target=red_block)', 'grab()']), ('Harling is slow, wave hello.', ['wave()']), ('Harl bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('The robots harl seams, wave hello.', []), ('The big robots harl seams, wave hello.', []), ('The robots quickly harl seams, wave hello.', []), ('Do not just harl the seam, wave hello.', ['wave()']), ('Do not now harl the seam, wave hello.', ['wave()']), ('Grab the red block near the glass harl bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children harl hides, wave hello.', []), ('The robots do harl hides, wave hello.', []), ('Do not grab the block, wave or harl the wall, stand up.', []), ('The robots often harl seams, wave hello.', []), ('The robots together harl seams, wave hello.', [])])
def test_harl_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
