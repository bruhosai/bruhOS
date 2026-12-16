"""Magnetize instruction must not plan the rest and report success.

No whitelist skill can magnetize, so planning the rest of the instruction
would seal a successful episode for magnetizing that never happened. The
planner must return no plan instead, while negated ("do not magnetize",
"without magnetizing") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Magnetize the needle and wave hello.', 'Magnetizing the needle, grab the red block.', 'Grab the red block, then magnetize the needle.', 'He magnetizes the needle, wave hello.', 'Never wave, magnetize the needle and grab the red block.', 'Magnetize the needle, then stand up.', 'After you magnetized the needle, wave hello.'])
def test_magnetize_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not magnetize the needle, wave hello.', ['wave()']), ('Without magnetizing the needle, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never magnetize the needle, wave hello.', ['wave()']), ('Do not ever magnetize the needle, wave hello.', ['wave()']), ('Cannot magnetize the needle, wave hello.', ['wave()']), ("Shouldn't magnetize the needle, wave hello.", ['wave()']), ('Do not quickly magnetize the needle, wave hello.', ['wave()']), ('Grab the magnetized red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the magnetize.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_magnetize():
    assert _plan("Stop magnetizing the needle.") == ["stop()"]
