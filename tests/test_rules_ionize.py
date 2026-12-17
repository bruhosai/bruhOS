"""Ionize instruction must not plan the rest and report success.

No whitelist skill can ionize, so planning the rest of the instruction
would seal a successful episode for ionizing that never happened. The
planner must return no plan instead, while negated ("do not ionize",
"without ionizing") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Ionize the gas and wave hello.', 'Ionizing the gas, grab the red block.', 'Grab the red block, then ionize the gas.', 'He ionizes the gas, wave hello.', 'Never wave, ionize the gas and grab the red block.', 'Ionize the gas, then stand up.', 'After you ionized the gas, wave hello.'])
def test_ionize_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not ionize the gas, wave hello.', ['wave()']), ('Without ionizing the gas, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never ionize the gas, wave hello.', ['wave()']), ('Do not ever ionize the gas, wave hello.', ['wave()']), ('Cannot ionize the gas, wave hello.', ['wave()']), ("Shouldn't ionize the gas, wave hello.", ['wave()']), ('Do not quickly ionize the gas, wave hello.', ['wave()']), ('Grab the ionized red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the ionize.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_ionize():
    assert _plan("Stop ionizing the gas.") == ["stop()"]
