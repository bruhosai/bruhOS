"""Ossify instruction must not plan the rest and report success.

No whitelist skill can ossify, so planning the rest of the instruction
would seal a successful episode for ossifying that never happened. The
planner must return no plan instead, while negated ("do not ossify",
"without ossifying") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Ossify the sample and wave hello.', 'Ossifying the sample, grab the red block.', 'Grab the red block, then ossify the sample.', 'He ossifies the sample, wave hello.', 'Never wave, ossify the sample and grab the red block.', 'Ossify the sample, then stand up.', 'After you ossified the sample, wave hello.'])
def test_ossify_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not ossify the sample, wave hello.', ['wave()']), ('Without ossifying the sample, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never ossify the sample, wave hello.', ['wave()']), ('Do not ever ossify the sample, wave hello.', ['wave()']), ('Cannot ossify the sample, wave hello.', ['wave()']), ("Shouldn't ossify the sample, wave hello.", ['wave()']), ('Do not quickly ossify the sample, wave hello.', ['wave()']), ('Grab the ossified red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the ossify.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_ossify():
    assert _plan("Stop ossifying the sample.") == ["stop()"]
