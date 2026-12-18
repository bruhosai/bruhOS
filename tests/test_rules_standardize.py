"""Standardize instruction must not plan the rest and report success.

No whitelist skill can standardize, so planning the rest of the instruction
would seal a successful episode for standardizing that never happened. The
planner must return no plan instead, while negated ("do not standardize",
"without standardizing") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Standardize the process and wave hello.', 'Standardizing the process, grab the red block.', 'Grab the red block, then standardize the process.', 'He standardizes the process, wave hello.', 'Never wave, standardize the process and grab the red block.', 'Standardize the process, then stand up.', 'After you standardized the process, wave hello.'])
def test_standardize_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not standardize the process, wave hello.', ['wave()']), ('Without standardizing the process, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never standardize the process, wave hello.', ['wave()']), ('Do not ever standardize the process, wave hello.', ['wave()']), ('Cannot standardize the process, wave hello.', ['wave()']), ("Shouldn't standardize the process, wave hello.", ['wave()']), ('Do not quickly standardize the process, wave hello.', ['wave()']), ('Grab the standardized red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the standardize.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_standardize():
    assert _plan("Stop standardizing the process.") == ["stop()"]
