"""Depreciate instruction must not plan the rest and report success.

No whitelist skill can depreciate, so planning the rest of the instruction
would seal a successful episode for depreciating that never happened. The
planner must return no plan instead, while negated ("do not depreciate",
"without depreciating") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Depreciate the asset and wave hello.', 'Depreciating the asset, grab the red block.', 'Grab the red block, then depreciate the asset.', 'He depreciates the asset, wave hello.', 'Never wave, depreciate the asset and grab the red block.', 'Depreciate the asset, then stand up.', 'After you depreciated the asset, wave hello.'])
def test_depreciate_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not depreciate the asset, wave hello.', ['wave()']), ('Without depreciating the asset, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never depreciate the asset, wave hello.', ['wave()']), ('Do not ever depreciate the asset, wave hello.', ['wave()']), ('Cannot depreciate the asset, wave hello.', ['wave()']), ("Shouldn't depreciate the asset, wave hello.", ['wave()']), ('Do not quickly depreciate the asset, wave hello.', ['wave()']), ('Grab the depreciated red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the depreciate.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_depreciate():
    assert _plan("Stop depreciating the asset.") == ["stop()"]
