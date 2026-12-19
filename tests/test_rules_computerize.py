"""Computerize instruction must not plan the rest and report success.

No whitelist skill can computerize, so planning the rest of the instruction
would seal a successful episode for computerizing that never happened. The
planner must return no plan instead, while negated ("do not computerize",
"without computerizing") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Computerize the records and wave hello.', 'Computerizing the records, grab the red block.', 'Grab the red block, then computerize the records.', 'He computerizes the records, wave hello.', 'Never wave, computerize the records and grab the red block.', 'Computerize the records, then stand up.', 'After you computerized the records, wave hello.'])
def test_computerize_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not computerize the records, wave hello.', ['wave()']), ('Without computerizing the records, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never computerize the records, wave hello.', ['wave()']), ('Do not ever computerize the records, wave hello.', ['wave()']), ('Cannot computerize the records, wave hello.', ['wave()']), ("Shouldn't computerize the records, wave hello.", ['wave()']), ('Do not quickly computerize the records, wave hello.', ['wave()']), ('Grab the computerized red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the computerize.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_computerize():
    assert _plan("Stop computerizing the records.") == ["stop()"]
