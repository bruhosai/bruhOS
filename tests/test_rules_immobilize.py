"""Immobilize instruction must not plan the rest and report success.

No whitelist skill can immobilize, so planning the rest of the instruction
would seal a successful episode for immobilizing that never happened. The
planner must return no plan instead, while negated ("do not immobilize",
"without immobilizing") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Immobilize the patient and wave hello.', 'Immobilizing the patient, grab the red block.', 'Grab the red block, then immobilize the patient.', 'He immobilizes the patient, wave hello.', 'Never wave, immobilize the patient and grab the red block.', 'Immobilize the patient, then stand up.', 'After you immobilized the patient, wave hello.'])
def test_immobilize_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not immobilize the patient, wave hello.', ['wave()']), ('Without immobilizing the patient, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never immobilize the patient, wave hello.', ['wave()']), ('Do not ever immobilize the patient, wave hello.', ['wave()']), ('Cannot immobilize the patient, wave hello.', ['wave()']), ("Shouldn't immobilize the patient, wave hello.", ['wave()']), ('Do not quickly immobilize the patient, wave hello.', ['wave()']), ('Grab the immobilized red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the immobilize.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_immobilize():
    assert _plan("Stop immobilizing the patient.") == ["stop()"]
