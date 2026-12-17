"""Aspirate instruction must not plan the rest and report success.

No whitelist skill can aspirate, so planning the rest of the instruction
would seal a successful episode for aspirating that never happened. The
planner must return no plan instead, while negated ("do not aspirate",
"without aspirating") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Aspirate the fluid and wave hello.', 'Aspirateing the fluid, grab the red block.', 'Grab the red block, then aspirate the fluid.', 'He aspirates the fluid, wave hello.', 'Never wave, aspirate the fluid and grab the red block.', 'Aspirate the fluid, then stand up.', 'After you aspirated the fluid, wave hello.'])
def test_aspirate_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not aspirate the fluid, wave hello.', ['wave()']), ('Without aspirating the fluid, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never aspirate the fluid, wave hello.', ['wave()']), ('Do not ever aspirate the fluid, wave hello.', ['wave()']), ('Cannot aspirate the fluid, wave hello.', ['wave()']), ("Shouldn't aspirate the fluid, wave hello.", ['wave()']), ('Do not quickly aspirate the fluid, wave hello.', ['wave()']), ('Grab the aspirated red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the aspirate.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_aspirate():
    assert _plan("Stop aspirating the fluid.") == ["stop()"]
