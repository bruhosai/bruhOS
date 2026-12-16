"""Tint instruction must not plan the rest and report success.

No whitelist skill can tint, so planning the rest of the instruction
would seal a successful episode for tinting that never happened. The
planner must return no plan instead, while negated ("do not tint",
"without tinting", coordinated "do not grab or tint"), noun/adjective
uses -- including modified and compound ones ("the red shiny new
tint bin", "my red tint bin", "the freshly tinted red block") --
and passive descriptions ("the red block that was tinted", "was freshly
tinted", "that got tinted", "that is getting tinted") plan exactly as before, and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Tint the window and wave hello.', 'Tinting the window, grab the red block.', 'Grab the red block, then tint the window.', 'He tints the window, wave hello.', 'Never wave, tint the window and grab the red block.', 'Tint the window, then stand up.'])
def test_tint_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not tint the window, wave hello.', ['wave()']), ('Without tinting the window, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never tint the window, wave hello.', ['wave()']), ('Do not ever tint the window, wave hello.', ['wave()']), ('Cannot tint the window, wave hello.', ['wave()']), ("Shouldn't tint the window, wave hello.", ['wave()']), ('Do not quickly tint the window, wave hello.', ['wave()']), ('Grab the red block near the tint bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red tint bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly tinted red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new tint bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red tint bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was tinted.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly tinted.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got tinted.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets tinted every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting tinted.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or tint the window, stand up.', ['stand_up()']), ('Do not grab the big red block or tint the window, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_tint():
    assert _plan('Stop tinting the window.') == ['stop()']

def test_tint_review_controls():
    assert _plan('Do not only tint the wall, wave hello.') == []
    assert _plan('Do not ever again tint the wall, wave hello.') == ['wave()']
    assert _plan('Grab the red block near the red shiny new bright tint bin.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that is now tinted.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just tinted.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that got tinted.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Never again tint the wall, wave hello.') == ['wave()']
