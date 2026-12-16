"""Purify instruction must not plan the rest and report success.

No whitelist skill can purify, so planning the rest of the instruction
would seal a successful episode for purifying that never happened. The
planner must return no plan instead, while negated ("do not purify",
"without purifying") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Purify the water and wave hello.', 'Purifying the water, grab the red block.', 'Grab the red block, then purify the water.', 'He purifies the water, wave hello.', 'Never wave, purify the water and grab the red block.', 'Purify the water, then stand up.'])
def test_purify_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not purify the water, wave hello.', ['wave()']), ('Without purifying the water, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never purify the water, wave hello.', ['wave()']), ('Do not ever purify the water, wave hello.', ['wave()']), ('Cannot purify the water, wave hello.', ['wave()']), ("Shouldn't purify the water, wave hello.", ['wave()']), ('Do not quickly purify the water, wave hello.', ['wave()']), ('Grab the red block near the purify bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red purify bin.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_purify():
    assert _plan('Stop purifying the water.') == ["stop()"]
