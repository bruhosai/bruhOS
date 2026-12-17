"""Transfuse instruction must not plan the rest and report success.

No whitelist skill can transfuse, so planning the rest of the instruction
would seal a successful episode for transfusing that never happened. The
planner must return no plan instead, while negated ("do not transfuse",
"without transfusing") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Transfuse the blood and wave hello.', 'Transfuseing the blood, grab the red block.', 'Grab the red block, then transfuse the blood.', 'He transfuses the blood, wave hello.', 'Never wave, transfuse the blood and grab the red block.', 'Transfuse the blood, then stand up.', 'After you transfused the blood, wave hello.'])
def test_transfuse_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not transfuse the blood, wave hello.', ['wave()']), ('Without transfusing the blood, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never transfuse the blood, wave hello.', ['wave()']), ('Do not ever transfuse the blood, wave hello.', ['wave()']), ('Cannot transfuse the blood, wave hello.', ['wave()']), ("Shouldn't transfuse the blood, wave hello.", ['wave()']), ('Do not quickly transfuse the blood, wave hello.', ['wave()']), ('Grab the transfused red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the transfuse.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_transfuse():
    assert _plan("Stop transfusing the blood.") == ["stop()"]
