"""Vaccinate instruction must not plan the rest and report success.

No whitelist skill can vaccinate, so planning the rest of the instruction
would seal a successful episode for vaccinating that never happened. The
planner must return no plan instead, while negated ("do not vaccinate",
"without vaccinating") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Vaccinate the patient and wave hello.', 'Vaccinating the patient, grab the red block.', 'Grab the red block, then vaccinate the patient.', 'He vaccinates the patient, wave hello.', 'Never wave, vaccinate the patient and grab the red block.', 'Vaccinate the patient, then stand up.', 'After you vaccinated the patient, wave hello.'])
def test_vaccinate_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not vaccinate the patient, wave hello.', ['wave()']), ('Without vaccinating the patient, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never vaccinate the patient, wave hello.', ['wave()']), ('Do not ever vaccinate the patient, wave hello.', ['wave()']), ('Cannot vaccinate the patient, wave hello.', ['wave()']), ("Shouldn't vaccinate the patient, wave hello.", ['wave()']), ('Do not quickly vaccinate the patient, wave hello.', ['wave()']), ('Grab the vaccinated red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the vaccinate.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_vaccinate():
    assert _plan("Stop vaccinating the patient.") == ["stop()"]
