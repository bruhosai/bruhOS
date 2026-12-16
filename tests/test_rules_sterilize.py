"""Sterilize instruction must not plan the rest and report success.

No whitelist skill can sterilize, so planning the rest of the instruction
would seal a successful episode for sterilizing that never happened. The
planner must return no plan instead, while negated ("do not sterilize",
"without sterilizing") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Sterilize the bottles and wave hello.', 'Sterilizing the bottles, grab the red block.', 'Grab the red block, then sterilize the bottles.', 'He sterilizes the bottles, wave hello.', 'Never wave, sterilize the bottles and grab the red block.', 'Sterilize the bottles, then stand up.', 'After you sterilized the bottles, wave hello.'])
def test_sterilize_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not sterilize the bottles, wave hello.', ['wave()']), ('Without sterilizing the bottles, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never sterilize the bottles, wave hello.', ['wave()']), ('Do not ever sterilize the bottles, wave hello.', ['wave()']), ('Cannot sterilize the bottles, wave hello.', ['wave()']), ("Shouldn't sterilize the bottles, wave hello.", ['wave()']), ('Do not quickly sterilize the bottles, wave hello.', ['wave()']), ('Grab the sterilized red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the sterilize.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_sterilize():
    assert _plan("Stop sterilizing the bottles.") == ["stop()"]
