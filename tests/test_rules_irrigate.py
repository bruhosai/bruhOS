"""Irrigate instruction must not plan the rest and report success.

No whitelist skill can irrigate, so planning the rest of the instruction
would seal a successful episode for irrigating that never happened. The
planner must return no plan instead, while negated ("do not irrigate",
"without irrigating") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Irrigate the field and wave hello.', 'Irrigating the field, grab the red block.', 'Grab the red block, then irrigate the field.', 'He irrigates the field, wave hello.', 'Never wave, irrigate the field and grab the red block.', 'Irrigate the field, then stand up.'])
def test_irrigate_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not irrigate the field, wave hello.', ['wave()']), ('Without irrigating the field, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never irrigate the field, wave hello.', ['wave()']), ('Do not ever irrigate the field, wave hello.', ['wave()']), ('Cannot irrigate the field, wave hello.', ['wave()']), ("Shouldn't irrigate the field, wave hello.", ['wave()']), ('Do not quickly irrigate the field, wave hello.', ['wave()']), ('Grab the red block near the irrigate bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red irrigate bin.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_irrigate():
    assert _plan('Stop irrigating the field.') == ["stop()"]
