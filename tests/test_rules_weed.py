"""Weed instruction must not plan the rest and report success.

No whitelist skill can weed, so planning the rest of the instruction
would seal a successful episode for weeding that never happened. The
planner must return no plan instead, while negated ("do not weed",
"without weeding") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Weed the garden and wave hello.', 'Weeding the garden, grab the red block.', 'Grab the red block, then weed the garden.', 'He weeds the garden, wave hello.', 'Never wave, weed the garden and grab the red block.', 'Weed the garden, then stand up.', 'After you weeded the garden, wave hello.'])
def test_weed_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not weed the garden, wave hello.', ['wave()']), ('Without weeding the garden, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never weed the garden, wave hello.', ['wave()']), ('Do not ever weed the garden, wave hello.', ['wave()']), ('Cannot weed the garden, wave hello.', ['wave()']), ("Shouldn't weed the garden, wave hello.", ['wave()']), ('Do not quickly weed the garden, wave hello.', ['wave()']), ('Grab the weeded red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the weed.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_weed():
    assert _plan("Stop weeding the garden.") == ["stop()"]
