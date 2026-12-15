"""Ret instruction must not plan the rest and report success.

No whitelist skill can ret, so planning the rest of the instruction
would seal a successful episode for retting that never happened. The
planner must return no plan instead, while negated ("do not ret",
"without retting") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Ret the flax and wave hello.', 'Retting the flax, grab the red block.', 'Grab the red block, then ret the flax.', 'He rets the flax, wave hello.', 'Never wave, ret the flax and grab the red block.', 'Ret the flax, then stand up.', 'After you retted the flax, wave hello.'])
def test_ret_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not ret the flax, wave hello.', ['wave()']), ('Without retting the flax, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never ret the flax, wave hello.', ['wave()']), ('Do not ever ret the flax, wave hello.', ['wave()']), ('Cannot ret the flax, wave hello.', ['wave()']), ("Shouldn't ret the flax, wave hello.", ['wave()']), ('Do not quickly ret the flax, wave hello.', ['wave()']), ('Grab the retted red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the retted flax.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_ret():
    assert _plan("Stop retting the flax.") == ["stop()"]
