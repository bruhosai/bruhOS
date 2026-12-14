"""Julienne instruction must not plan the rest and report success.

No whitelist skill can julienne, so planning the rest of the instruction
would seal a successful episode for julienning that never happened. The
planner must return no plan instead, while negated ("do not julienne",
"without julienning") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Julienne the carrots and wave hello.', 'Julienning the carrots, grab the red block.', 'Grab the red block, then julienne the carrots.', 'He juliennes the carrots, wave hello.', 'Never wave, julienne the carrots and grab the red block.', 'Julienne the carrots, then stand up.', 'After you julienned the carrots, wave hello.'])
def test_julienne_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not julienne the carrots, wave hello.', ['wave()']), ('Without julienning the carrots, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never julienne the carrots, wave hello.', ['wave()']), ('Do not ever julienne the carrots, wave hello.', ['wave()']), ('Cannot julienne the carrots, wave hello.', ['wave()']), ("Shouldn't julienne the carrots, wave hello.", ['wave()']), ('Do not quickly julienne the carrots, wave hello.', ['wave()']), ('Grab the julienne red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the julienned red block.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_julienne():
    assert _plan("Stop julienning the carrots.") == ["stop()"]
