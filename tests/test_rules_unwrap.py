"""Unwrap instruction must not plan the rest and report success.

No whitelist skill can unwrap, so planning the rest of the instruction
would seal a successful episode for unwrapping that never happened. The
planner must return no plan instead, while negated ("do not unwrap",
"without unwrapping") uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Unwrap the gift and wave hello.', 'Unwrapping the gift, grab the red block.', 'Grab the red block, then unwrap the gift.', 'He unwraps the gift, wave hello.', 'Never wave, unwrap the gift and grab the red block.', 'Unwrap the gift, then stand up.'])
def test_unwrap_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not unwrap the gift, wave hello.', ['wave()']), ('Without unwrapping the gift, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never unwrap the gift, wave hello.', ['wave()']), ('Do not ever unwrap the gift, wave hello.', ['wave()']), ('Cannot unwrap the gift, wave hello.', ['wave()']), ("Shouldn't unwrap the gift, wave hello.", ['wave()']), ('Do not quickly unwrap the gift, wave hello.', ['wave()']), ('Grab the unwrapped red block.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_unwrap():
    assert _plan('Stop unwrapping the gift.') == ["stop()"]
