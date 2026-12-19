"""Bureaucratize instruction must not plan the rest and report success.

No whitelist skill can bureaucratize, so planning the rest of the instruction
would seal a successful episode for bureaucratizing that never happened. The
planner must return no plan instead, while negated ("do not bureaucratize",
"without bureaucratizing") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Bureaucratize the office and wave hello.', 'Bureaucratizing the office, grab the red block.', 'Grab the red block, then bureaucratize the office.', 'He bureaucratizes the office, wave hello.', 'Never wave, bureaucratize the office and grab the red block.', 'Bureaucratize the office, then stand up.', 'After you bureaucratized the office, wave hello.'])
def test_bureaucratize_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not bureaucratize the office, wave hello.', ['wave()']), ('Without bureaucratizing the office, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never bureaucratize the office, wave hello.', ['wave()']), ('Do not ever bureaucratize the office, wave hello.', ['wave()']), ('Cannot bureaucratize the office, wave hello.', ['wave()']), ("Shouldn't bureaucratize the office, wave hello.", ['wave()']), ('Do not quickly bureaucratize the office, wave hello.', ['wave()']), ('Grab the bureaucratized red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the bureaucratize.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_bureaucratize():
    assert _plan("Stop bureaucratizing the office.") == ["stop()"]
