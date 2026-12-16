"""Underline instruction must not plan the rest and report success.

No whitelist skill can underline, so planning the rest of the instruction
would seal a successful episode for underlining that never happened. The
planner must return no plan instead, while negated ("do not underline",
"without underlining", coordinated "do not grab or underline"), noun/adjective
uses -- including modified and compound ones ("the red shiny new
underline bin", "my red underline bin", "the freshly underlined red block") --
and passive descriptions ("the red block that was underlined", "was freshly
underlined") plan exactly as before, and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Underline the passage and wave hello.', 'Underlining the passage, grab the red block.', 'Grab the red block, then underline the passage.', 'He underlines the passage, wave hello.', 'Never wave, underline the passage and grab the red block.', 'Underline the passage, then stand up.'])
def test_underline_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not underline the passage, wave hello.', ['wave()']), ('Without underlining the passage, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never underline the passage, wave hello.', ['wave()']), ('Do not ever underline the passage, wave hello.', ['wave()']), ('Cannot underline the passage, wave hello.', ['wave()']), ("Shouldn't underline the passage, wave hello.", ['wave()']), ('Do not quickly underline the passage, wave hello.', ['wave()']), ('Grab the red block near the underline bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red underline bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly underlined red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new underline bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red underline bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was underlined.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly underlined.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or underline the passage, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_underline():
    assert _plan('Stop underlining the passage.') == ['stop()']


def test_underline_not_only_is_an_instruction():
    assert _plan('Not only Underline the cabinet, also wave hello.') == []


def test_underline_four_modifier_noun_now_and_gets_passive_controls():
    assert _plan('Grab the red block near the big red shiny new underline bin.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that is now underlined.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that gets underlined.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Do not grab the big red block or underline the thing, stand up.') == ['stand_up()']
