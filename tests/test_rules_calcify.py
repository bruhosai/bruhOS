"""Calcify instruction must not plan the rest and report success.

No whitelist skill can calcify, so planning the rest of the instruction
would seal a successful episode for calcifying that never happened. The
planner must return no plan instead, while negated ("do not calcify",
"without calcifying") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Calcify the sample and wave hello.', 'Calcifying the sample, grab the red block.', 'Grab the red block, then calcify the sample.', 'He calcifies the sample, wave hello.', 'Never wave, calcify the sample and grab the red block.', 'Calcify the sample, then stand up.', 'After you calcified the sample, wave hello.'])
def test_calcify_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not calcify the sample, wave hello.', ['wave()']), ('Without calcifying the sample, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never calcify the sample, wave hello.', ['wave()']), ('Do not ever calcify the sample, wave hello.', ['wave()']), ('Cannot calcify the sample, wave hello.', ['wave()']), ("Shouldn't calcify the sample, wave hello.", ['wave()']), ('Do not quickly calcify the sample, wave hello.', ['wave()']), ('Grab the calcified red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the calcify.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_calcify():
    assert _plan("Stop calcifying the sample.") == ["stop()"]
