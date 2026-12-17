"""Quarantine instruction must not plan the rest and report success.

No whitelist skill can quarantine, so planning the rest of the instruction
would seal a successful episode for quarantining that never happened. The
planner must return no plan instead, while negated ("do not quarantine",
"without quarantining") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Quarantine the patient and wave hello.', 'Quarantining the patient, grab the red block.', 'Grab the red block, then quarantine the patient.', 'He quarantines the patient, wave hello.', 'Never wave, quarantine the patient and grab the red block.', 'Quarantine the patient, then stand up.', 'After you quarantined the patient, wave hello.'])
def test_quarantine_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not quarantine the patient, wave hello.', ['wave()']), ('Without quarantining the patient, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never quarantine the patient, wave hello.', ['wave()']), ('Do not ever quarantine the patient, wave hello.', ['wave()']), ('Cannot quarantine the patient, wave hello.', ['wave()']), ("Shouldn't quarantine the patient, wave hello.", ['wave()']), ('Do not quickly quarantine the patient, wave hello.', ['wave()']), ('Grab the quarantined red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the quarantine.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_quarantine():
    assert _plan("Stop quarantining the patient.") == ["stop()"]
