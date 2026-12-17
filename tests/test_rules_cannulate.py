"""Cannulate instruction must not plan the rest and report success.

No whitelist skill can cannulate, so planning the rest of the instruction
would seal a successful episode for cannulating that never happened. The
planner must return no plan instead, while negated ("do not cannulate",
"without cannulating") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Cannulate the patient and wave hello.', 'Cannulating the patient, grab the red block.', 'Grab the red block, then cannulate the patient.', 'He cannulates the patient, wave hello.', 'Never wave, cannulate the patient and grab the red block.', 'Cannulate the patient, then stand up.', 'After you cannulated the patient, wave hello.'])
def test_cannulate_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not cannulate the patient, wave hello.', ['wave()']), ('Without cannulating the patient, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never cannulate the patient, wave hello.', ['wave()']), ('Do not ever cannulate the patient, wave hello.', ['wave()']), ('Cannot cannulate the patient, wave hello.', ['wave()']), ("Shouldn't cannulate the patient, wave hello.", ['wave()']), ('Do not quickly cannulate the patient, wave hello.', ['wave()']), ('Grab the cannulated red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the cannulate.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_cannulate():
    assert _plan("Stop cannulating the patient.") == ["stop()"]
