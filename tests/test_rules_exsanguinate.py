"""Exsanguinate instruction must not plan the rest and report success.

No whitelist skill can exsanguinate, so planning the rest of the instruction
would seal a successful episode for exsanguinating that never happened. The
planner must return no plan instead, while negated ("do not exsanguinate",
"without exsanguinating") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Exsanguinate the patient and wave hello.', 'Exsanguinating the patient, grab the red block.', 'Grab the red block, then exsanguinate the patient.', 'He exsanguinates the patient, wave hello.', 'Never wave, exsanguinate the patient and grab the red block.', 'Exsanguinate the patient, then stand up.', 'After you exsanguinated the patient, wave hello.'])
def test_exsanguinate_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not exsanguinate the patient, wave hello.', ['wave()']), ('Without exsanguinating the patient, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never exsanguinate the patient, wave hello.', ['wave()']), ('Do not ever exsanguinate the patient, wave hello.', ['wave()']), ('Cannot exsanguinate the patient, wave hello.', ['wave()']), ("Shouldn't exsanguinate the patient, wave hello.", ['wave()']), ('Do not quickly exsanguinate the patient, wave hello.', ['wave()']), ('Grab the exsanguinated red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the exsanguinate.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_exsanguinate():
    assert _plan("Stop exsanguinating the patient.") == ["stop()"]
