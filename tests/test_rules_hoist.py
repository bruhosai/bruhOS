"""Hoist instruction must not plan the rest and report success.

No whitelist skill can hoist, so planning the rest of the instruction
would seal a successful episode for hoisting that never happened. The
planner must return no plan instead, while negated ("do not hoist",
"without hoisting") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Hoist the crate and wave hello.', 'Hoisting the crate, grab the red block.', 'Grab the red block, then hoist the crate.', 'He hoists the crate, wave hello.', 'Never wave, hoist the crate and grab the red block.', 'Hoist the crate, then stand up.'])
def test_hoist_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not hoist the crate, wave hello.', ['wave()']), ('Without hoisting the crate, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never hoist the crate, wave hello.', ['wave()']), ('Do not ever hoist the crate, wave hello.', ['wave()']), ('Cannot hoist the crate, wave hello.', ['wave()']), ("Shouldn't hoist the crate, wave hello.", ['wave()']), ('Do not quickly hoist the crate, wave hello.', ['wave()']), ('Grab the red block near the hoist bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red hoist bin.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_hoist():
    assert _plan('Stop hoisting the crate.') == ["stop()"]
