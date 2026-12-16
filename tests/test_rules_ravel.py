"""Ravel instruction must not plan the rest and report success.

No whitelist skill can ravel, so planning the rest of the instruction
would seal a successful episode for raveling that never happened. The
planner must return no plan instead, while negated ("do not ravel",
"without raveling") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Ravel the yarn and wave hello.', 'Raveling the yarn, grab the red block.', 'Grab the red block, then ravel the yarn.', 'He ravels the yarn, wave hello.', 'Never wave, ravel the yarn and grab the red block.', 'Ravel the yarn, then stand up.', 'After you raveled the yarn, wave hello.'])
def test_ravel_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not ravel the yarn, wave hello.', ['wave()']), ('Without raveling the yarn, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never ravel the yarn, wave hello.', ['wave()']), ('Do not ever ravel the yarn, wave hello.', ['wave()']), ('Cannot ravel the yarn, wave hello.', ['wave()']), ("Shouldn't ravel the yarn, wave hello.", ['wave()']), ('Do not quickly ravel the yarn, wave hello.', ['wave()']), ('Grab the raveled red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the raveled yarn.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_ravel():
    assert _plan("Stop raveling the yarn.") == ["stop()"]
