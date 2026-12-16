"""Prune instruction must not plan the rest and report success.

No whitelist skill can prune, so planning the rest of the instruction
would seal a successful episode for pruning that never happened. The
planner must return no plan instead, while negated ("do not prune",
"without pruning") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Prune the roses and wave hello.', 'Pruning the roses, grab the red block.', 'Grab the red block, then prune the roses.', 'He prunes the roses, wave hello.', 'Never wave, prune the roses and grab the red block.', 'Prune the roses, then stand up.'])
def test_prune_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not prune the roses, wave hello.', ['wave()']), ('Without pruning the roses, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never prune the roses, wave hello.', ['wave()']), ('Do not ever prune the roses, wave hello.', ['wave()']), ('Cannot prune the roses, wave hello.', ['wave()']), ("Shouldn't prune the roses, wave hello.", ['wave()']), ('Do not quickly prune the roses, wave hello.', ['wave()']), ('Grab the red block near the prune.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the dried prune, wave hello.', ['wave()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_prune():
    assert _plan('Stop pruning the roses.') == ["stop()"]
