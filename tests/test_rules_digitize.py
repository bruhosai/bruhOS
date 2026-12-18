"""Digitize instruction must not plan the rest and report success.

No whitelist skill can digitize, so planning the rest of the instruction
would seal a successful episode for digitizing that never happened. The
planner must return no plan instead, while negated ("do not digitize",
"without digitizing") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Digitize the records and wave hello.', 'Digitizing the records, grab the red block.', 'Grab the red block, then digitize the records.', 'He digitizes the records, wave hello.', 'Never wave, digitize the records and grab the red block.', 'Digitize the records, then stand up.', 'After you digitized the records, wave hello.'])
def test_digitize_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not digitize the records, wave hello.', ['wave()']), ('Without digitizing the records, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never digitize the records, wave hello.', ['wave()']), ('Do not ever digitize the records, wave hello.', ['wave()']), ('Cannot digitize the records, wave hello.', ['wave()']), ("Shouldn't digitize the records, wave hello.", ['wave()']), ('Do not quickly digitize the records, wave hello.', ['wave()']), ('Grab the digitized red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the digitize.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_digitize():
    assert _plan("Stop digitizing the records.") == ["stop()"]
