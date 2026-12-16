"""Smelt instruction must not plan the rest and report success.

No whitelist skill can smelt, so planning the rest of the instruction
would seal a successful episode for smelting that never happened. The
planner must return no plan instead, while negated ("do not smelt",
"without smelting") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Smelt the ore and wave hello.', 'Smelting the ore, grab the red block.', 'Grab the red block, then smelt the ore.', 'He smelts the ore, wave hello.', 'Never wave, smelt the ore and grab the red block.', 'Smelt the ore, then stand up.', 'After you smelted the ore, wave hello.'])
def test_smelt_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not smelt the ore, wave hello.', ['wave()']), ('Without smelting the ore, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never smelt the ore, wave hello.', ['wave()']), ('Do not ever smelt the ore, wave hello.', ['wave()']), ('Cannot smelt the ore, wave hello.', ['wave()']), ("Shouldn't smelt the ore, wave hello.", ['wave()']), ('Do not quickly smelt the ore, wave hello.', ['wave()']), ('Grab the smelted red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the smelt.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_smelt():
    assert _plan("Stop smelting the ore.") == ["stop()"]
