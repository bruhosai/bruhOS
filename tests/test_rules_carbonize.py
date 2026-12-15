"""Carbonize instruction must not plan the rest and report success.

No whitelist skill can carbonize, so planning the rest of the instruction
would seal a successful episode for carbonizing that never happened. The
planner must return no plan instead, while negated ("do not carbonize",
"without carbonizing") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Carbonize the wool and wave hello.', 'Carbonizing the wool, grab the red block.', 'Grab the red block, then carbonize the wool.', 'He carbonizes the wool, wave hello.', 'Never wave, carbonize the wool and grab the red block.', 'Carbonize the wool, then stand up.', 'After you carbonized the wool, wave hello.'])
def test_carbonize_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not carbonize the wool, wave hello.', ['wave()']), ('Without carbonizing the wool, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never carbonize the wool, wave hello.', ['wave()']), ('Do not ever carbonize the wool, wave hello.', ['wave()']), ('Cannot carbonize the wool, wave hello.', ['wave()']), ("Shouldn't carbonize the wool, wave hello.", ['wave()']), ('Do not quickly carbonize the wool, wave hello.', ['wave()']), ('Grab the carbonized red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the carbonized wool.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_carbonize():
    assert _plan("Stop carbonizing the wool.") == ["stop()"]
