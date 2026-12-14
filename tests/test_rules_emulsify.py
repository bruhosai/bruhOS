"""Emulsify instruction must not plan the rest and report success.

No whitelist skill can emulsify, so planning the rest of the instruction
would seal a successful episode for emulsifying that never happened. The
planner must return no plan instead, while negated ("do not emulsify",
"without emulsifying") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Emulsify the sauce and wave hello.', 'Emulsifying the sauce, grab the red block.', 'Grab the red block, then emulsify the sauce.', 'He emulsifies the sauce, wave hello.', 'Never wave, emulsify the sauce and grab the red block.', 'Emulsify the sauce, then stand up.', 'After you emulsified the sauce, wave hello.'])
def test_emulsify_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not emulsify the sauce, wave hello.', ['wave()']), ('Without emulsifying the sauce, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never emulsify the sauce, wave hello.', ['wave()']), ('Do not ever emulsify the sauce, wave hello.', ['wave()']), ('Cannot emulsify the sauce, wave hello.', ['wave()']), ("Shouldn't emulsify the sauce, wave hello.", ['wave()']), ('Do not quickly emulsify the sauce, wave hello.', ['wave()']), ('Grab the emulsify red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the emulsified red block.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_emulsify():
    assert _plan("Stop emulsifying the sauce.") == ["stop()"]
