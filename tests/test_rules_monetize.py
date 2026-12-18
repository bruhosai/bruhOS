"""Monetize instruction must not plan the rest and report success.

No whitelist skill can monetize, so planning the rest of the instruction
would seal a successful episode for monetizing that never happened. The
planner must return no plan instead, while negated ("do not monetize",
"without monetizing") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Monetize the asset and wave hello.', 'Monetizing the asset, grab the red block.', 'Grab the red block, then monetize the asset.', 'He monetizes the asset, wave hello.', 'Never wave, monetize the asset and grab the red block.', 'Monetize the asset, then stand up.', 'After you monetized the asset, wave hello.'])
def test_monetize_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not monetize the asset, wave hello.', ['wave()']), ('Without monetizing the asset, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never monetize the asset, wave hello.', ['wave()']), ('Do not ever monetize the asset, wave hello.', ['wave()']), ('Cannot monetize the asset, wave hello.', ['wave()']), ("Shouldn't monetize the asset, wave hello.", ['wave()']), ('Do not quickly monetize the asset, wave hello.', ['wave()']), ('Grab the monetized red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the monetize.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_monetize():
    assert _plan("Stop monetizing the asset.") == ["stop()"]
