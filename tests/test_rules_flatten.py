"""Flatten instruction must not plan the rest and report success.

No whitelist skill can flatten, so planning the rest of the instruction
would seal a successful episode for flattening that never happened. The
planner must return no plan instead, while negated ("do not flatten",
"without flattening") uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Flatten the dough and wave hello.', 'Flattening the dough, grab the red block.', 'Grab the red block, then flatten the dough.', 'He flattens the dough, wave hello.', 'Never wave, flatten the dough and grab the red block.', 'Flatten the dough, then stand up.', 'After you flattened the dough, wave hello.'])
def test_flatten_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not flatten the dough, wave hello.', ['wave()']), ('Without flattening the dough, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never flatten the dough, wave hello.', ['wave()']), ('Do not ever flatten the dough, wave hello.', ['wave()']), ('Cannot flatten the dough, wave hello.', ['wave()']), ("Shouldn't flatten the dough, wave hello.", ['wave()']), ('Do not quickly flatten the dough, wave hello.', ['wave()'])])
def test_plain_negated_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_flatten():
    assert _plan("Stop flattening the dough.") == ["stop()"]
