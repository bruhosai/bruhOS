"""Gild instruction must not plan the rest and report success.

No whitelist skill can gild, so planning the rest of the instruction
would seal a successful episode for gilding that never happened. The
planner must return no plan instead, while negated ("do not gild",
"without gilding", coordinated "do not grab or gild"), noun/adjective
uses -- including modified and compound ones ("the red shiny new
gild bin", "my red gild bin", "the freshly gilded red block") --
and passive descriptions ("the red block that was gilded", "was freshly
gilded", "that got gilded", "that is getting gilded") plan exactly as before, and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Gild the frame and wave hello.', 'Gilding the frame, grab the red block.', 'Grab the red block, then gild the frame.', 'He gilds the frame, wave hello.', 'Never wave, gild the frame and grab the red block.', 'Gild the frame, then stand up.'])
def test_gild_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not gild the frame, wave hello.', ['wave()']), ('Without gilding the frame, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never gild the frame, wave hello.', ['wave()']), ('Do not ever gild the frame, wave hello.', ['wave()']), ('Cannot gild the frame, wave hello.', ['wave()']), ("Shouldn't gild the frame, wave hello.", ['wave()']), ('Do not quickly gild the frame, wave hello.', ['wave()']), ('Grab the red block near the gild bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red gild bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly gilded red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new gild bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red gild bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was gilded.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly gilded.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got gilded.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets gilded every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting gilded.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or gild the frame, stand up.', ['stand_up()']), ('Do not grab the big red block or gild the frame, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_gild():
    assert _plan('Stop gilding the frame.') == ['stop()']

def test_gild_review_controls():
    assert _plan('Do not only gild the wall, wave hello.') == []
    assert _plan('Do not ever again gild the wall, wave hello.') == ['wave()']
    assert _plan('Grab the red block near the red shiny new bright gild bin.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that is now gilded.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just gilded.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that got gilded.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Gilt the frame and wave hello.') == []
    assert _plan('Grab the red block that was gilt.') == ['walk_toward(target=red_block)', 'grab()']
