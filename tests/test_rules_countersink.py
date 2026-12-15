"""Countersink instruction must not plan the rest and report success.

No whitelist skill can countersink, so planning the rest of the instruction
would seal a successful episode for countersinking that never happened. The
planner must return no plan instead, while negated ("do not countersink",
"without countersinking") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Countersink the hole and wave hello.', 'Countersinking the hole, grab the red block.', 'Grab the red block, then countersink the hole.', 'He countersinks the hole, wave hello.', 'Never wave, countersink the hole and grab the red block.', 'Countersink the hole, then stand up.', 'After you countersunk the hole, wave hello.'])
def test_countersink_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not countersink the hole, wave hello.', ['wave()']), ('Without countersinking the hole, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never countersink the hole, wave hello.', ['wave()']), ('Do not ever countersink the hole, wave hello.', ['wave()']), ('Cannot countersink the hole, wave hello.', ['wave()']), ("Shouldn't countersink the hole, wave hello.", ['wave()']), ('Do not quickly countersink the hole, wave hello.', ['wave()']), ('Grab the countersunk red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the countersink.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_countersink():
    assert _plan("Stop countersinking the hole.") == ["stop()"]
