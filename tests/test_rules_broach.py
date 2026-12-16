"""Broach instruction must not plan the rest and report success.

No whitelist skill can broach, so planning the rest of the instruction
would seal a successful episode for broaching that never happened. The
planner must return no plan instead, while negated ("do not broach",
"without broaching") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Broach the keyway and wave hello.', 'Broaching the keyway, grab the red block.', 'Grab the red block, then broach the keyway.', 'He broaches the keyway, wave hello.', 'Never wave, broach the keyway and grab the red block.', 'Broach the keyway, then stand up.', 'After you broached the keyway, wave hello.'])
def test_broach_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not broach the keyway, wave hello.', ['wave()']), ('Without broaching the keyway, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never broach the keyway, wave hello.', ['wave()']), ('Do not ever broach the keyway, wave hello.', ['wave()']), ('Cannot broach the keyway, wave hello.', ['wave()']), ("Shouldn't broach the keyway, wave hello.", ['wave()']), ('Do not quickly broach the keyway, wave hello.', ['wave()']), ('Grab the broached red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the broach.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_broach():
    assert _plan("Stop broaching the keyway.") == ["stop()"]
