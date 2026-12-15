"""Drape instruction must not plan the rest and report success.

No whitelist skill can drape, so planning the rest of the instruction
would seal a successful episode for draping that never happened. The
planner must return no plan instead, while negated ("do not drape",
"without draping") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Drape the fabric and wave hello.', 'Draping the fabric, grab the red block.', 'Grab the red block, then drape the fabric.', 'He drapes the fabric, wave hello.', 'Never wave, drape the fabric and grab the red block.', 'Drape the fabric, then stand up.', 'After you draped the fabric, wave hello.'])
def test_drape_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not drape the fabric, wave hello.', ['wave()']), ('Without draping the fabric, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never drape the fabric, wave hello.', ['wave()']), ('Do not ever drape the fabric, wave hello.', ['wave()']), ('Cannot drape the fabric, wave hello.', ['wave()']), ("Shouldn't drape the fabric, wave hello.", ['wave()']), ('Do not quickly drape the fabric, wave hello.', ['wave()']), ('Grab the draped red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the draped fabric.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_drape():
    assert _plan("Stop draping the fabric.") == ["stop()"]
