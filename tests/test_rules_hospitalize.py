"""Hospitalize instruction must not plan the rest and report success.

No whitelist skill can hospitalize, so planning the rest of the instruction
would seal a successful episode for hospitalizing that never happened. The
planner must return no plan instead, while negated ("do not hospitalize",
"without hospitalizing") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Hospitalize the patient and wave hello.', 'Hospitalizing the patient, grab the red block.', 'Grab the red block, then hospitalize the patient.', 'He hospitalizes the patient, wave hello.', 'Never wave, hospitalize the patient and grab the red block.', 'Hospitalize the patient, then stand up.', 'After you hospitalized the patient, wave hello.'])
def test_hospitalize_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not hospitalize the patient, wave hello.', ['wave()']), ('Without hospitalizing the patient, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never hospitalize the patient, wave hello.', ['wave()']), ('Do not ever hospitalize the patient, wave hello.', ['wave()']), ('Cannot hospitalize the patient, wave hello.', ['wave()']), ("Shouldn't hospitalize the patient, wave hello.", ['wave()']), ('Do not quickly hospitalize the patient, wave hello.', ['wave()']), ('Grab the hospitalized red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the hospitalize.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_hospitalize():
    assert _plan("Stop hospitalizing the patient.") == ["stop()"]
