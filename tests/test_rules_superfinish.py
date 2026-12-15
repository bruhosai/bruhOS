"""Superfinish instruction must not plan the rest and report success.

No whitelist skill can superfinish, so planning the rest of the instruction
would seal a successful episode for superfinishing that never happened. The
planner must return no plan instead, while negated ("do not superfinish",
"without superfinishing") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Superfinish the shaft and wave hello.', 'Superfinishing the shaft, grab the red block.', 'Grab the red block, then superfinish the shaft.', 'He superfinishes the shaft, wave hello.', 'Never wave, superfinish the shaft and grab the red block.', 'Superfinish the shaft, then stand up.', 'After you superfinished the shaft, wave hello.'])
def test_superfinish_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not superfinish the shaft, wave hello.', ['wave()']), ('Without superfinishing the shaft, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never superfinish the shaft, wave hello.', ['wave()']), ('Do not ever superfinish the shaft, wave hello.', ['wave()']), ('Cannot superfinish the shaft, wave hello.', ['wave()']), ("Shouldn't superfinish the shaft, wave hello.", ['wave()']), ('Do not quickly superfinish the shaft, wave hello.', ['wave()']), ('Grab the superfinished red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the superfinished shaft.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_superfinish():
    assert _plan("Stop superfinishing the shaft.") == ["stop()"]
