"""Flip instruction must not plan the rest and report success.

No whitelist skill can flip, so planning the rest of the instruction
would seal a successful episode for flipping that never happened. The
planner must return no plan instead, while negated ("do not flip",
"without flipping") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Flip the pancake and wave hello.', 'Flipping the pancake, grab the red block.', 'Grab the red block, then flip the pancake.', 'He flips the pancake, wave hello.', 'Never wave, flip the pancake and grab the red block.', 'Flip the pancake, then stand up.'])
def test_flip_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not flip the pancake, wave hello.', ['wave()']), ('Without flipping the pancake, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never flip the pancake, wave hello.', ['wave()']), ('Do not ever flip the pancake, wave hello.', ['wave()']), ('Cannot flip the pancake, wave hello.', ['wave()']), ("Shouldn't flip the pancake, wave hello.", ['wave()']), ('Do not quickly flip the pancake, wave hello.', ['wave()']), ('Grab the red block near the flip chart.', ['walk_toward(target=red_block)', 'grab()']), ('Grab my flip phone, wave hello.', ['wave()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_flip():
    assert _plan('Stop flipping the pancake.') == ["stop()"]
