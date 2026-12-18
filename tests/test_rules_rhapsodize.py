"""Rhapsodize instruction must not plan the rest and report success.

No whitelist skill can rhapsodize, so planning the rest of the instruction
would seal a successful episode for rhapsodizing that never happened. The
planner must return no plan instead, while negated ("do not rhapsodize",
"without rhapsodizing") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Rhapsodize the theme and wave hello.', 'Rhapsodizing the theme, grab the red block.', 'Grab the red block, then rhapsodize the theme.', 'He rhapsodizes the theme, wave hello.', 'Never wave, rhapsodize the theme and grab the red block.', 'Rhapsodize the theme, then stand up.', 'After you rhapsodized the theme, wave hello.'])
def test_rhapsodize_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not rhapsodize the theme, wave hello.', ['wave()']), ('Without rhapsodizing the theme, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never rhapsodize the theme, wave hello.', ['wave()']), ('Do not ever rhapsodize the theme, wave hello.', ['wave()']), ('Cannot rhapsodize the theme, wave hello.', ['wave()']), ("Shouldn't rhapsodize the theme, wave hello.", ['wave()']), ('Do not quickly rhapsodize the theme, wave hello.', ['wave()']), ('Grab the rhapsodized red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the rhapsodize.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_rhapsodize():
    assert _plan("Stop rhapsodizing the theme.") == ["stop()"]
