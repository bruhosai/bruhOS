"""Ventilate instruction must not plan the rest and report success.

No whitelist skill can ventilate, so planning the rest of the instruction
would seal a successful episode for ventilating that never happened. The
planner must return no plan instead, while negated ("do not ventilate",
"without ventilating") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Ventilate the patient and wave hello.', 'Ventilating the patient, grab the red block.', 'Grab the red block, then ventilate the patient.', 'He ventilates the patient, wave hello.', 'Never wave, ventilate the patient and grab the red block.', 'Ventilate the patient, then stand up.', 'After you ventilated the patient, wave hello.'])
def test_ventilate_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not ventilate the patient, wave hello.', ['wave()']), ('Without ventilating the patient, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never ventilate the patient, wave hello.', ['wave()']), ('Do not ever ventilate the patient, wave hello.', ['wave()']), ('Cannot ventilate the patient, wave hello.', ['wave()']), ("Shouldn't ventilate the patient, wave hello.", ['wave()']), ('Do not quickly ventilate the patient, wave hello.', ['wave()']), ('Grab the ventilated red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the ventilate.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_ventilate():
    assert _plan("Stop ventilating the patient.") == ["stop()"]
