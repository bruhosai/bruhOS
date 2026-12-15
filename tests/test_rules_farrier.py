"""Farrier instruction must not plan the rest and report success.

No whitelist skill can farrier, so planning the rest of the instruction
would seal a successful episode for farriering that never happened. The
planner must return no plan instead, while negated ("do not farrier",
"without farriering") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Farrier the horse and wave hello.', 'Farriering the horse, grab the red block.', 'Grab the red block, then farrier the horse.', 'He farriers the horse, wave hello.', 'Never wave, farrier the horse and grab the red block.', 'Farrier the horse, then stand up.', 'After you farriered the horse, wave hello.'])
def test_farrier_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not farrier the horse, wave hello.', ['wave()']), ('Without farriering the horse, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never farrier the horse, wave hello.', ['wave()']), ('Do not ever farrier the horse, wave hello.', ['wave()']), ('Cannot farrier the horse, wave hello.', ['wave()']), ("Shouldn't farrier the horse, wave hello.", ['wave()']), ('Do not quickly farrier the horse, wave hello.', ['wave()']), ('Grab the farriered red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the farriered horse.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_farrier():
    assert _plan("Stop farriering the horse.") == ["stop()"]
