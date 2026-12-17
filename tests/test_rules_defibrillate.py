"""Defibrillate instruction must not plan the rest and report success.

No whitelist skill can defibrillate, so planning the rest of the instruction
would seal a successful episode for defibrillating that never happened. The
planner must return no plan instead, while negated ("do not defibrillate",
"without defibrillating") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Defibrillate the patient and wave hello.', 'Defibrillateing the patient, grab the red block.', 'Grab the red block, then defibrillate the patient.', 'He defibrillates the patient, wave hello.', 'Never wave, defibrillate the patient and grab the red block.', 'Defibrillate the patient, then stand up.', 'After you defibrillated the patient, wave hello.'])
def test_defibrillate_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not defibrillate the patient, wave hello.', ['wave()']), ('Without defibrillating the patient, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never defibrillate the patient, wave hello.', ['wave()']), ('Do not ever defibrillate the patient, wave hello.', ['wave()']), ('Cannot defibrillate the patient, wave hello.', ['wave()']), ("Shouldn't defibrillate the patient, wave hello.", ['wave()']), ('Do not quickly defibrillate the patient, wave hello.', ['wave()']), ('Grab the defibrillated red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the defibrillate.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_defibrillate():
    assert _plan("Stop defibrillating the patient.") == ["stop()"]
