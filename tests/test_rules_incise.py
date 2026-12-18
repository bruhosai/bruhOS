"""Incise instruction must not plan the rest and report success.

No whitelist skill can incise, so planning the rest of the instruction
would seal a successful episode for incising that never happened. The
planner must return no plan instead, while negated ("do not incise",
"without incising") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Incise the patient and wave hello.', 'Incising the patient, grab the red block.', 'Grab the red block, then incise the patient.', 'He incises the patient, wave hello.', 'Never wave, incise the patient and grab the red block.', 'Incise the patient, then stand up.', 'After you incised the patient, wave hello.'])
def test_incise_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not incise the patient, wave hello.', ['wave()']), ('Without incising the patient, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never incise the patient, wave hello.', ['wave()']), ('Do not ever incise the patient, wave hello.', ['wave()']), ('Cannot incise the patient, wave hello.', ['wave()']), ("Shouldn't incise the patient, wave hello.", ['wave()']), ('Do not quickly incise the patient, wave hello.', ['wave()']), ('Grab the incised red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the incise.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_incise():
    assert _plan("Stop incising the patient.") == ["stop()"]
