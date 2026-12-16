"""Shear instruction must not plan the rest and report success.

No whitelist skill can shear, so planning the rest of the instruction
would seal a successful episode for shearing that never happened. The
planner must return no plan instead, while negated ("do not shear",
"without shearing") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Shear the sheet and wave hello.', 'Shearing the sheet, grab the red block.', 'Grab the red block, then shear the sheet.', 'He shears the sheet, wave hello.', 'Never wave, shear the sheet and grab the red block.', 'Shear the sheet, then stand up.', 'After you sheared the sheet, wave hello.'])
def test_shear_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not shear the sheet, wave hello.', ['wave()']), ('Without shearing the sheet, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never shear the sheet, wave hello.', ['wave()']), ('Do not ever shear the sheet, wave hello.', ['wave()']), ('Cannot shear the sheet, wave hello.', ['wave()']), ("Shouldn't shear the sheet, wave hello.", ['wave()']), ('Do not quickly shear the sheet, wave hello.', ['wave()']), ('Grab the sheared red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the shear.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_shear():
    assert _plan("Stop shearing the sheet.") == ["stop()"]
