"""Auscultate instruction must not plan the rest and report success.

No whitelist skill can auscultate, so planning the rest of the instruction
would seal a successful episode for auscultating that never happened. The
planner must return no plan instead, while negated ("do not auscultate",
"without auscultating") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Auscultate the patient and wave hello.', 'Auscultating the patient, grab the red block.', 'Grab the red block, then auscultate the patient.', 'He auscultates the patient, wave hello.', 'Never wave, auscultate the patient and grab the red block.', 'Auscultate the patient, then stand up.', 'After you auscultated the patient, wave hello.'])
def test_auscultate_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not auscultate the patient, wave hello.', ['wave()']), ('Without auscultating the patient, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never auscultate the patient, wave hello.', ['wave()']), ('Do not ever auscultate the patient, wave hello.', ['wave()']), ('Cannot auscultate the patient, wave hello.', ['wave()']), ("Shouldn't auscultate the patient, wave hello.", ['wave()']), ('Do not quickly auscultate the patient, wave hello.', ['wave()']), ('Grab the auscultated red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the auscultate.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_auscultate():
    assert _plan("Stop auscultating the patient.") == ["stop()"]
