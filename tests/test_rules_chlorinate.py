"""Chlorinate instruction must not plan the rest and report success.

No whitelist skill can chlorinate, so planning the rest of the instruction
would seal a successful episode for chlorinating that never happened. The
planner must return no plan instead, while negated ("do not chlorinate",
"without chlorinating") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Chlorinate the water and wave hello.', 'Chlorinating the water, grab the red block.', 'Grab the red block, then chlorinate the water.', 'He chlorinates the water, wave hello.', 'Never wave, chlorinate the water and grab the red block.', 'Chlorinate the water, then stand up.', 'After you chlorinated the water, wave hello.'])
def test_chlorinate_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not chlorinate the water, wave hello.', ['wave()']), ('Without chlorinating the water, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never chlorinate the water, wave hello.', ['wave()']), ('Do not ever chlorinate the water, wave hello.', ['wave()']), ('Cannot chlorinate the water, wave hello.', ['wave()']), ("Shouldn't chlorinate the water, wave hello.", ['wave()']), ('Do not quickly chlorinate the water, wave hello.', ['wave()']), ('Grab the chlorinated red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the chlorinated water.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_chlorinate():
    assert _plan("Stop chlorinating the water.") == ["stop()"]
