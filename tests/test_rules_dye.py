"""Dye instruction must not plan the rest and report success.

No whitelist skill can dye, so planning the rest of the instruction
would seal a successful episode for dyeing that never happened. The
planner must return no plan instead, while negated ("do not dye",
"without dyeing") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Dye the shirt and wave hello.', 'Dyeing the shirt, grab the red block.', 'Grab the red block, then dye the shirt.', 'He dyes the shirt, wave hello.', 'Never wave, dye the shirt and grab the red block.', 'Dye the shirt, then stand up.'])
def test_dye_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not dye the shirt, wave hello.', ['wave()']), ('Without dyeing the shirt, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never dye the shirt, wave hello.', ['wave()']), ('Do not ever dye the shirt, wave hello.', ['wave()']), ('Cannot dye the shirt, wave hello.', ['wave()']), ("Shouldn't dye the shirt, wave hello.", ['wave()']), ('Do not quickly dye the shirt, wave hello.', ['wave()']), ('Grab the red block near the dye.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the hair dye, wave hello.', ['wave()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_dye():
    assert _plan('Stop dyeing the shirt.') == ["stop()"]
