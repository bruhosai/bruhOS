"""Petrify instruction must not plan the rest and report success.

No whitelist skill can petrify, so planning the rest of the instruction
would seal a successful episode for petrifying that never happened. The
planner must return no plan instead, while negated ("do not petrify",
"without petrifying") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Petrify the wood and wave hello.', 'Petrifying the wood, grab the red block.', 'Grab the red block, then petrify the wood.', 'He petrifies the wood, wave hello.', 'Never wave, petrify the wood and grab the red block.', 'Petrify the wood, then stand up.', 'After you petrified the wood, wave hello.'])
def test_petrify_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not petrify the wood, wave hello.', ['wave()']), ('Without petrifying the wood, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never petrify the wood, wave hello.', ['wave()']), ('Do not ever petrify the wood, wave hello.', ['wave()']), ('Cannot petrify the wood, wave hello.', ['wave()']), ("Shouldn't petrify the wood, wave hello.", ['wave()']), ('Do not quickly petrify the wood, wave hello.', ['wave()']), ('Grab the petrified red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the petrify.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_petrify():
    assert _plan("Stop petrifying the wood.") == ["stop()"]
