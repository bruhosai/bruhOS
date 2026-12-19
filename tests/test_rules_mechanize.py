"""Mechanize instruction must not plan the rest and report success.

No whitelist skill can mechanize, so planning the rest of the instruction
would seal a successful episode for mechanizing that never happened. The
planner must return no plan instead, while negated ("do not mechanize",
"without mechanizing") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Mechanize the factory and wave hello.', 'Mechanizing the factory, grab the red block.', 'Grab the red block, then mechanize the factory.', 'He mechanizes the factory, wave hello.', 'Never wave, mechanize the factory and grab the red block.', 'Mechanize the factory, then stand up.', 'After you mechanized the factory, wave hello.'])
def test_mechanize_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not mechanize the factory, wave hello.', ['wave()']), ('Without mechanizing the factory, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never mechanize the factory, wave hello.', ['wave()']), ('Do not ever mechanize the factory, wave hello.', ['wave()']), ('Cannot mechanize the factory, wave hello.', ['wave()']), ("Shouldn't mechanize the factory, wave hello.", ['wave()']), ('Do not quickly mechanize the factory, wave hello.', ['wave()']), ('Grab the mechanized red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the mechanize.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_mechanize():
    assert _plan("Stop mechanizing the factory.") == ["stop()"]
