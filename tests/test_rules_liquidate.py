"""Liquidate instruction must not plan the rest and report success.

No whitelist skill can liquidate, so planning the rest of the instruction
would seal a successful episode for liquidating that never happened. The
planner must return no plan instead, while negated ("do not liquidate",
"without liquidating") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Liquidate the assets and wave hello.', 'Liquidating the assets, grab the red block.', 'Grab the red block, then liquidate the assets.', 'He liquidates the assets, wave hello.', 'Never wave, liquidate the assets and grab the red block.', 'Liquidate the assets, then stand up.', 'After you liquidated the assets, wave hello.'])
def test_liquidate_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not liquidate the assets, wave hello.', ['wave()']), ('Without liquidating the assets, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never liquidate the assets, wave hello.', ['wave()']), ('Do not ever liquidate the assets, wave hello.', ['wave()']), ('Cannot liquidate the assets, wave hello.', ['wave()']), ("Shouldn't liquidate the assets, wave hello.", ['wave()']), ('Do not quickly liquidate the assets, wave hello.', ['wave()']), ('Grab the liquidated red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the liquidate.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_liquidate():
    assert _plan("Stop liquidating the assets.") == ["stop()"]
