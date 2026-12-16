"""Broil instruction must not plan the rest and report success.

No whitelist skill can broil, so planning the rest of the instruction
would seal a successful episode for broiling that never happened. The
planner must return no plan instead, while negated ("do not broil",
"without broiling") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Broil the salmon and wave hello.', 'Broiling the salmon, grab the red block.', 'Grab the red block, then broil the salmon.', 'He broils the salmon, wave hello.', 'Never wave, broil the salmon and grab the red block.', 'Broil the salmon, then stand up.'])
def test_broil_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not broil the salmon, wave hello.', ['wave()']), ('Without broiling the salmon, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never broil the salmon, wave hello.', ['wave()']), ('Do not ever broil the salmon, wave hello.', ['wave()']), ('Cannot broil the salmon, wave hello.', ['wave()']), ("Shouldn't broil the salmon, wave hello.", ['wave()']), ('Do not quickly broil the salmon, wave hello.', ['wave()']), ('Grab the red block near the broil bin.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_broil():
    assert _plan('Stop broiling the salmon.') == ["stop()"]
