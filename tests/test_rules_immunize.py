"""Immunize instruction must not plan the rest and report success.

No whitelist skill can immunize, so planning the rest of the instruction
would seal a successful episode for immunizing that never happened. The
planner must return no plan instead, while negated ("do not immunize",
"without immunizing") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Immunize the patient and wave hello.', 'Immunizing the patient, grab the red block.', 'Grab the red block, then immunize the patient.', 'He immunizes the patient, wave hello.', 'Never wave, immunize the patient and grab the red block.', 'Immunize the patient, then stand up.', 'After you immunized the patient, wave hello.'])
def test_immunize_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not immunize the patient, wave hello.', ['wave()']), ('Without immunizing the patient, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never immunize the patient, wave hello.', ['wave()']), ('Do not ever immunize the patient, wave hello.', ['wave()']), ('Cannot immunize the patient, wave hello.', ['wave()']), ("Shouldn't immunize the patient, wave hello.", ['wave()']), ('Do not quickly immunize the patient, wave hello.', ['wave()']), ('Grab the immunized red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the immunize.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_immunize():
    assert _plan("Stop immunizing the patient.") == ["stop()"]
