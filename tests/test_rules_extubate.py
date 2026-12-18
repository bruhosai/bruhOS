"""Extubate instruction must not plan the rest and report success.

No whitelist skill can extubate, so planning the rest of the instruction
would seal a successful episode for extubating that never happened. The
planner must return no plan instead, while negated ("do not extubate",
"without extubating") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Extubate the patient and wave hello.', 'Extubating the patient, grab the red block.', 'Grab the red block, then extubate the patient.', 'He extubates the patient, wave hello.', 'Never wave, extubate the patient and grab the red block.', 'Extubate the patient, then stand up.', 'After you extubated the patient, wave hello.'])
def test_extubate_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not extubate the patient, wave hello.', ['wave()']), ('Without extubating the patient, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never extubate the patient, wave hello.', ['wave()']), ('Do not ever extubate the patient, wave hello.', ['wave()']), ('Cannot extubate the patient, wave hello.', ['wave()']), ("Shouldn't extubate the patient, wave hello.", ['wave()']), ('Do not quickly extubate the patient, wave hello.', ['wave()']), ('Grab the extubated red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the extubate.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_extubate():
    assert _plan("Stop extubating the patient.") == ["stop()"]
