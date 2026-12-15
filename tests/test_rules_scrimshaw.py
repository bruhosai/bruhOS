"""Scrimshaw instruction must not plan the rest and report success.

No whitelist skill can scrimshaw, so planning the rest of the instruction
would seal a successful episode for scrimshawing that never happened. The
planner must return no plan instead, while negated ("do not scrimshaw",
"without scrimshawing") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Scrimshaw the bone and wave hello.', 'Scrimshawing the bone, grab the red block.', 'Grab the red block, then scrimshaw the bone.', 'He scrimshaws the bone, wave hello.', 'Never wave, scrimshaw the bone and grab the red block.', 'Scrimshaw the bone, then stand up.', 'After you scrimshawed the bone, wave hello.'])
def test_scrimshaw_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not scrimshaw the bone, wave hello.', ['wave()']), ('Without scrimshawing the bone, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never scrimshaw the bone, wave hello.', ['wave()']), ('Do not ever scrimshaw the bone, wave hello.', ['wave()']), ('Cannot scrimshaw the bone, wave hello.', ['wave()']), ("Shouldn't scrimshaw the bone, wave hello.", ['wave()']), ('Do not quickly scrimshaw the bone, wave hello.', ['wave()']), ('Grab the scrimshawed red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the scrimshawed bone.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_scrimshaw():
    assert _plan("Stop scrimshawing the bone.") == ["stop()"]
