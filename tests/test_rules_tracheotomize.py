"""Tracheotomize instruction must not plan the rest and report success.

No whitelist skill can tracheotomize, so planning the rest of the instruction
would seal a successful episode for tracheotomizing that never happened. The
planner must return no plan instead, while negated ("do not tracheotomize",
"without tracheotomizing") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Tracheotomize the patient and wave hello.', 'Tracheotomizing the patient, grab the red block.', 'Grab the red block, then tracheotomize the patient.', 'He tracheotomizes the patient, wave hello.', 'Never wave, tracheotomize the patient and grab the red block.', 'Tracheotomize the patient, then stand up.', 'After you tracheotomized the patient, wave hello.'])
def test_tracheotomize_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not tracheotomize the patient, wave hello.', ['wave()']), ('Without tracheotomizing the patient, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never tracheotomize the patient, wave hello.', ['wave()']), ('Do not ever tracheotomize the patient, wave hello.', ['wave()']), ('Cannot tracheotomize the patient, wave hello.', ['wave()']), ("Shouldn't tracheotomize the patient, wave hello.", ['wave()']), ('Do not quickly tracheotomize the patient, wave hello.', ['wave()']), ('Grab the tracheotomized red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the tracheotomize.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_tracheotomize():
    assert _plan("Stop tracheotomizing the patient.") == ["stop()"]
