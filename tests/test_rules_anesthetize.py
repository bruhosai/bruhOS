"""Anesthetize instruction must not plan the rest and report success.

No whitelist skill can anesthetize, so planning the rest of the instruction
would seal a successful episode for anesthetizing that never happened. The
planner must return no plan instead, while negated ("do not anesthetize",
"without anesthetizing") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Anesthetize the patient and wave hello.', 'Anesthetizeing the patient, grab the red block.', 'Grab the red block, then anesthetize the patient.', 'He anesthetizes the patient, wave hello.', 'Never wave, anesthetize the patient and grab the red block.', 'Anesthetize the patient, then stand up.', 'After you anesthetized the patient, wave hello.'])
def test_anesthetize_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not anesthetize the patient, wave hello.', ['wave()']), ('Without anesthetizing the patient, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never anesthetize the patient, wave hello.', ['wave()']), ('Do not ever anesthetize the patient, wave hello.', ['wave()']), ('Cannot anesthetize the patient, wave hello.', ['wave()']), ("Shouldn't anesthetize the patient, wave hello.", ['wave()']), ('Do not quickly anesthetize the patient, wave hello.', ['wave()']), ('Grab the anesthetized red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the anesthetize.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_anesthetize():
    assert _plan("Stop anesthetizing the patient.") == ["stop()"]
