"""Nebulize instruction must not plan the rest and report success.

No whitelist skill can nebulize, so planning the rest of the instruction
would seal a successful episode for nebulizing that never happened. The
planner must return no plan instead, while negated ("do not nebulize",
"without nebulizing") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Nebulize the patient and wave hello.', 'Nebulizing the patient, grab the red block.', 'Grab the red block, then nebulize the patient.', 'He nebulizes the patient, wave hello.', 'Never wave, nebulize the patient and grab the red block.', 'Nebulize the patient, then stand up.', 'After you nebulized the patient, wave hello.'])
def test_nebulize_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not nebulize the patient, wave hello.', ['wave()']), ('Without nebulizing the patient, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never nebulize the patient, wave hello.', ['wave()']), ('Do not ever nebulize the patient, wave hello.', ['wave()']), ('Cannot nebulize the patient, wave hello.', ['wave()']), ("Shouldn't nebulize the patient, wave hello.", ['wave()']), ('Do not quickly nebulize the patient, wave hello.', ['wave()']), ('Grab the nebulized red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the nebulize.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_nebulize():
    assert _plan("Stop nebulizing the patient.") == ["stop()"]
