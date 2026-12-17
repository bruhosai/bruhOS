"""Recrystallize instruction must not plan the rest and report success.

No whitelist skill can recrystallize, so planning the rest of the instruction
would seal a successful episode for recrystallizing that never happened. The
planner must return no plan instead, while negated ("do not recrystallize",
"without recrystallizing") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Recrystallize the sample and wave hello.', 'Recrystallizeing the sample, grab the red block.', 'Grab the red block, then recrystallize the sample.', 'He recrystallizes the sample, wave hello.', 'Never wave, recrystallize the sample and grab the red block.', 'Recrystallize the sample, then stand up.', 'After you recrystallized the sample, wave hello.'])
def test_recrystallize_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not recrystallize the sample, wave hello.', ['wave()']), ('Without recrystallizing the sample, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never recrystallize the sample, wave hello.', ['wave()']), ('Do not ever recrystallize the sample, wave hello.', ['wave()']), ('Cannot recrystallize the sample, wave hello.', ['wave()']), ("Shouldn't recrystallize the sample, wave hello.", ['wave()']), ('Do not quickly recrystallize the sample, wave hello.', ['wave()']), ('Grab the recrystallized red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the recrystallize.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_recrystallize():
    assert _plan("Stop recrystallizing the sample.") == ["stop()"]
