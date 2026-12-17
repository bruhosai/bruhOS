"""Palpate instruction must not plan the rest and report success.

No whitelist skill can palpate, so planning the rest of the instruction
would seal a successful episode for palpating that never happened. The
planner must return no plan instead, while negated ("do not palpate",
"without palpating") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Palpate the patient and wave hello.', 'Palpating the patient, grab the red block.', 'Grab the red block, then palpate the patient.', 'He palpates the patient, wave hello.', 'Never wave, palpate the patient and grab the red block.', 'Palpate the patient, then stand up.', 'After you palpated the patient, wave hello.'])
def test_palpate_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not palpate the patient, wave hello.', ['wave()']), ('Without palpating the patient, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never palpate the patient, wave hello.', ['wave()']), ('Do not ever palpate the patient, wave hello.', ['wave()']), ('Cannot palpate the patient, wave hello.', ['wave()']), ("Shouldn't palpate the patient, wave hello.", ['wave()']), ('Do not quickly palpate the patient, wave hello.', ['wave()']), ('Grab the palpated red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the palpate.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_palpate():
    assert _plan("Stop palpating the patient.") == ["stop()"]
