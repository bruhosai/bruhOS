"""Medicate instruction must not plan the rest and report success.

No whitelist skill can medicate, so planning the rest of the instruction
would seal a successful episode for medicating that never happened. The
planner must return no plan instead, while negated ("do not medicate",
"without medicating") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Medicate the patient and wave hello.', 'Medicating the patient, grab the red block.', 'Grab the red block, then medicate the patient.', 'He medicates the patient, wave hello.', 'Never wave, medicate the patient and grab the red block.', 'Medicate the patient, then stand up.', 'After you medicated the patient, wave hello.'])
def test_medicate_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not medicate the patient, wave hello.', ['wave()']), ('Without medicating the patient, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never medicate the patient, wave hello.', ['wave()']), ('Do not ever medicate the patient, wave hello.', ['wave()']), ('Cannot medicate the patient, wave hello.', ['wave()']), ("Shouldn't medicate the patient, wave hello.", ['wave()']), ('Do not quickly medicate the patient, wave hello.', ['wave()']), ('Grab the medicated red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the medicate.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_medicate():
    assert _plan("Stop medicating the patient.") == ["stop()"]
