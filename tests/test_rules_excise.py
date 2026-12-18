"""Excise instruction must not plan the rest and report success.

No whitelist skill can excise, so planning the rest of the instruction
would seal a successful episode for excising that never happened. The
planner must return no plan instead, while negated ("do not excise",
"without excising") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Excise the patient and wave hello.', 'Excising the patient, grab the red block.', 'Grab the red block, then excise the patient.', 'He excises the patient, wave hello.', 'Never wave, excise the patient and grab the red block.', 'Excise the patient, then stand up.', 'After you excised the patient, wave hello.'])
def test_excise_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not excise the patient, wave hello.', ['wave()']), ('Without excising the patient, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never excise the patient, wave hello.', ['wave()']), ('Do not ever excise the patient, wave hello.', ['wave()']), ('Cannot excise the patient, wave hello.', ['wave()']), ("Shouldn't excise the patient, wave hello.", ['wave()']), ('Do not quickly excise the patient, wave hello.', ['wave()']), ('Grab the excised red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the excise.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_excise():
    assert _plan("Stop excising the patient.") == ["stop()"]
