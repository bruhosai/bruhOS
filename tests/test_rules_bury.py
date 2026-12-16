"""Bury instruction must not plan the rest and report success.

No whitelist skill can bury, so planning the rest of the instruction
would seal a successful episode for burying that never happened. The
planner must return no plan instead, while negated ("do not bury",
"without burying") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Bury the capsule and wave hello.', 'Burying the capsule, grab the red block.', 'Grab the red block, then bury the capsule.', 'He buries the capsule, wave hello.', 'Never wave, bury the capsule and grab the red block.', 'Bury the capsule, then stand up.'])
def test_bury_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not bury the capsule, wave hello.', ['wave()']), ('Without burying the capsule, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never bury the capsule, wave hello.', ['wave()']), ('Do not ever bury the capsule, wave hello.', ['wave()']), ('Cannot bury the capsule, wave hello.', ['wave()']), ("Shouldn't bury the capsule, wave hello.", ['wave()']), ('Do not quickly bury the capsule, wave hello.', ['wave()']), ('Grab the red block near the bury bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red bury bin.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_bury():
    assert _plan('Stop burying the capsule.') == ["stop()"]
