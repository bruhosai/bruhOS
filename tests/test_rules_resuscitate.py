"""Resuscitate instruction must not plan the rest and report success.

No whitelist skill can resuscitate, so planning the rest of the instruction
would seal a successful episode for resuscitating that never happened. The
planner must return no plan instead, while negated ("do not resuscitate",
"without resuscitating") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Resuscitate the patient and wave hello.', 'Resuscitating the patient, grab the red block.', 'Grab the red block, then resuscitate the patient.', 'He resuscitates the patient, wave hello.', 'Never wave, resuscitate the patient and grab the red block.', 'Resuscitate the patient, then stand up.', 'After you resuscitated the patient, wave hello.'])
def test_resuscitate_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not resuscitate the patient, wave hello.', ['wave()']), ('Without resuscitating the patient, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never resuscitate the patient, wave hello.', ['wave()']), ('Do not ever resuscitate the patient, wave hello.', ['wave()']), ('Cannot resuscitate the patient, wave hello.', ['wave()']), ("Shouldn't resuscitate the patient, wave hello.", ['wave()']), ('Do not quickly resuscitate the patient, wave hello.', ['wave()']), ('Grab the resuscitated red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the resuscitate.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_resuscitate():
    assert _plan("Stop resuscitating the patient.") == ["stop()"]
