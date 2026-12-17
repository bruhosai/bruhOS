"""Catheterize instruction must not plan the rest and report success.

No whitelist skill can catheterize, so planning the rest of the instruction
would seal a successful episode for catheterizing that never happened. The
planner must return no plan instead, while negated ("do not catheterize",
"without catheterizing") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Catheterize the patient and wave hello.', 'Catheterizing the patient, grab the red block.', 'Grab the red block, then catheterize the patient.', 'He catheterizes the patient, wave hello.', 'Never wave, catheterize the patient and grab the red block.', 'Catheterize the patient, then stand up.', 'After you catheterized the patient, wave hello.'])
def test_catheterize_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not catheterize the patient, wave hello.', ['wave()']), ('Without catheterizing the patient, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never catheterize the patient, wave hello.', ['wave()']), ('Do not ever catheterize the patient, wave hello.', ['wave()']), ('Cannot catheterize the patient, wave hello.', ['wave()']), ("Shouldn't catheterize the patient, wave hello.", ['wave()']), ('Do not quickly catheterize the patient, wave hello.', ['wave()']), ('Grab the catheterized red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the catheterize.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_catheterize():
    assert _plan("Stop catheterizing the patient.") == ["stop()"]
