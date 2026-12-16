"""Scarify instruction must not plan the rest and report success.

No whitelist skill can scarify, so planning the rest of the instruction
would seal a successful episode for scarifying that never happened. The
planner must return no plan instead, while negated ("do not scarify",
"without scarifying", coordinated "do not grab or scarify"), noun/adjective
uses -- including modified and compound ones ("the red shiny new
scarify bin", "my red scarify bin", "the freshly scarified red block") --
and passive descriptions ("the red block that was scarified", "was freshly
scarified", "that got scarified", "that is getting scarified") plan exactly as before, and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Scarify the lawn and wave hello.', 'Scarifying the lawn, grab the red block.', 'Grab the red block, then scarify the lawn.', 'He scarifies the lawn, wave hello.', 'Never wave, scarify the lawn and grab the red block.', 'Scarify the lawn, then stand up.'])
def test_scarify_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not scarify the lawn, wave hello.', ['wave()']), ('Without scarifying the lawn, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never scarify the lawn, wave hello.', ['wave()']), ('Do not ever scarify the lawn, wave hello.', ['wave()']), ('Cannot scarify the lawn, wave hello.', ['wave()']), ("Shouldn't scarify the lawn, wave hello.", ['wave()']), ('Do not quickly scarify the lawn, wave hello.', ['wave()']), ('Grab the red block near the scarify bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red scarify bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly scarified red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new scarify bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red scarify bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was scarified.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly scarified.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got scarified.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets scarified every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting scarified.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or scarify the lawn, stand up.', ['stand_up()']), ('Do not grab the big red block or scarify the lawn, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_scarify():
    assert _plan('Stop scarifying the lawn.') == ['stop()']


@pytest.mark.parametrize("text,expected", [('The robot scarifies the lawn, wave hello.', []), ('The robot must scarify the lawn, wave hello.', []), ('My robot scarifies the lawn, wave hello.', []), ('Grab that freshly scarified red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not ever again scarify the lawn, wave hello.', ['wave()']), ('Do not only scarify the lawn, wave hello.', []), ('Grab the red block near the big shiny new red scarify bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was just scarified.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is now scarified.', ['walk_toward(target=red_block)', 'grab()'])])
def test_scarify_subject_and_demonstrative_controls(text, expected):
    assert _plan(text) == expected
