"""Prescribe instruction must not plan the rest and report success.

No whitelist skill can prescribe, so planning the rest of the instruction
would seal a successful episode for prescribing that never happened. The
planner must return no plan instead, while negated ("do not prescribe",
"without prescribing") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Prescribe the medicine and wave hello.', 'Prescribing the medicine, grab the red block.', 'Grab the red block, then prescribe the medicine.', 'He prescribes the medicine, wave hello.', 'Never wave, prescribe the medicine and grab the red block.', 'Prescribe the medicine, then stand up.', 'After you prescribed the medicine, wave hello.'])
def test_prescribe_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not prescribe the medicine, wave hello.', ['wave()']), ('Without prescribing the medicine, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never prescribe the medicine, wave hello.', ['wave()']), ('Do not ever prescribe the medicine, wave hello.', ['wave()']), ('Cannot prescribe the medicine, wave hello.', ['wave()']), ("Shouldn't prescribe the medicine, wave hello.", ['wave()']), ('Do not quickly prescribe the medicine, wave hello.', ['wave()']), ('Grab the prescribed red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the prescribe.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_prescribe():
    assert _plan("Stop prescribing the medicine.") == ["stop()"]
