"""Intubate instruction must not plan the rest and report success.

No whitelist skill can intubate, so planning the rest of the instruction
would seal a successful episode for intubating that never happened. The
planner must return no plan instead, while negated ("do not intubate",
"without intubating") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Intubate the patient and wave hello.', 'Intubateing the patient, grab the red block.', 'Grab the red block, then intubate the patient.', 'He intubates the patient, wave hello.', 'Never wave, intubate the patient and grab the red block.', 'Intubate the patient, then stand up.', 'After you intubated the patient, wave hello.'])
def test_intubate_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not intubate the patient, wave hello.', ['wave()']), ('Without intubating the patient, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never intubate the patient, wave hello.', ['wave()']), ('Do not ever intubate the patient, wave hello.', ['wave()']), ('Cannot intubate the patient, wave hello.', ['wave()']), ("Shouldn't intubate the patient, wave hello.", ['wave()']), ('Do not quickly intubate the patient, wave hello.', ['wave()']), ('Grab the intubated red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the intubate.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_intubate():
    assert _plan("Stop intubating the patient.") == ["stop()"]
