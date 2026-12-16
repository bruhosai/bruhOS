"""Aerate instruction must not plan the rest and report success.

No whitelist skill can aerate, so planning the rest of the instruction
would seal a successful episode for aerating that never happened. The
planner must return no plan instead, while negated ("do not aerate",
"without aerating") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Aerate the soil and wave hello.', 'Aerating the soil, grab the red block.', 'Grab the red block, then aerate the soil.', 'He aerates the soil, wave hello.', 'Never wave, aerate the soil and grab the red block.', 'Aerate the soil, then stand up.'])
def test_aerate_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not aerate the soil, wave hello.', ['wave()']), ('Without aerating the soil, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never aerate the soil, wave hello.', ['wave()']), ('Do not ever aerate the soil, wave hello.', ['wave()']), ('Cannot aerate the soil, wave hello.', ['wave()']), ("Shouldn't aerate the soil, wave hello.", ['wave()']), ('Do not quickly aerate the soil, wave hello.', ['wave()']), ('Grab the red block near the aerate bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly aerated red block.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_aerate():
    assert _plan('Stop aerating the soil.') == ["stop()"]
