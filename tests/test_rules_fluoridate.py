"""Fluoridate instruction must not plan the rest and report success.

No whitelist skill can fluoridate, so planning the rest of the instruction
would seal a successful episode for fluoridating that never happened. The
planner must return no plan instead, while negated ("do not fluoridate",
"without fluoridating") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Fluoridate the water and wave hello.', 'Fluoridating the water, grab the red block.', 'Grab the red block, then fluoridate the water.', 'He fluoridates the water, wave hello.', 'Never wave, fluoridate the water and grab the red block.', 'Fluoridate the water, then stand up.', 'After you fluoridated the water, wave hello.'])
def test_fluoridate_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not fluoridate the water, wave hello.', ['wave()']), ('Without fluoridating the water, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never fluoridate the water, wave hello.', ['wave()']), ('Do not ever fluoridate the water, wave hello.', ['wave()']), ('Cannot fluoridate the water, wave hello.', ['wave()']), ("Shouldn't fluoridate the water, wave hello.", ['wave()']), ('Do not quickly fluoridate the water, wave hello.', ['wave()']), ('Grab the fluoridated red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the fluoridate.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_fluoridate():
    assert _plan("Stop fluoridating the water.") == ["stop()"]
