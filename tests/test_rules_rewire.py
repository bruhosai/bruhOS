"""Rewire instruction must not plan the rest and report success.

No whitelist skill can rewire, so planning the rest of the instruction
would seal a successful episode for rewiring that never happened. The
planner must return no plan instead, while negated ("do not rewire",
"without rewiring", coordinated "do not grab or rewire"), noun/adjective
uses -- including modified and compound ones ("the red shiny new
rewire bin", "my red rewire bin", "the freshly rewired red block") --
and passive descriptions ("the red block that was rewired", "was freshly
rewired", "that got rewired", "that is getting rewired") plan exactly as before, and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Rewire the lamp and wave hello.', 'Rewiring the lamp, grab the red block.', 'Grab the red block, then rewire the lamp.', 'He rewires the lamp, wave hello.', 'Never wave, rewire the lamp and grab the red block.', 'Rewire the lamp, then stand up.'])
def test_rewire_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not rewire the lamp, wave hello.', ['wave()']), ('Without rewiring the lamp, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never rewire the lamp, wave hello.', ['wave()']), ('Do not ever rewire the lamp, wave hello.', ['wave()']), ('Cannot rewire the lamp, wave hello.', ['wave()']), ("Shouldn't rewire the lamp, wave hello.", ['wave()']), ('Do not quickly rewire the lamp, wave hello.', ['wave()']), ('Grab the red block near the rewire bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red rewire bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly rewired red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new rewire bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red rewire bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was rewired.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly rewired.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got rewired.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets rewired every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting rewired.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or rewire the lamp, stand up.', ['stand_up()']), ('Do not grab the big red block or rewire the lamp, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_rewire():
    assert _plan('Stop rewiring the lamp.') == ['stop()']


@pytest.mark.parametrize("text,expected", [('The robot rewires the lamp, wave hello.', []), ('The robot must rewire the lamp, wave hello.', []), ('My robot rewires the lamp, wave hello.', []), ('Grab that freshly rewired red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not ever again rewire the lamp, wave hello.', ['wave()']), ('Do not only rewire the lamp, wave hello.', []), ('Grab the red block near the big shiny new red rewire bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was just rewired.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is now rewired.', ['walk_toward(target=red_block)', 'grab()'])])
def test_rewire_subject_and_demonstrative_controls(text, expected):
    assert _plan(text) == expected
