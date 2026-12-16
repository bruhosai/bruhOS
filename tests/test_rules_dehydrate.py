"""Dehydrate instruction must not plan the rest and report success.

No whitelist skill can dehydrate, so planning the rest of the instruction
would seal a successful episode for dehydrating that never happened. The
planner must return no plan instead, while negated ("do not dehydrate",
"without dehydrating") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Dehydrate the fruit and wave hello.', 'Dehydrating the fruit, grab the red block.', 'Grab the red block, then dehydrate the fruit.', 'He dehydrates the fruit, wave hello.', 'Never wave, dehydrate the fruit and grab the red block.', 'Dehydrate the fruit, then stand up.', 'After you dehydrated the fruit, wave hello.'])
def test_dehydrate_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not dehydrate the fruit, wave hello.', ['wave()']), ('Without dehydrating the fruit, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never dehydrate the fruit, wave hello.', ['wave()']), ('Do not ever dehydrate the fruit, wave hello.', ['wave()']), ('Cannot dehydrate the fruit, wave hello.', ['wave()']), ("Shouldn't dehydrate the fruit, wave hello.", ['wave()']), ('Do not quickly dehydrate the fruit, wave hello.', ['wave()']), ('Grab the dehydrated red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the dehydrate.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_dehydrate():
    assert _plan("Stop dehydrating the fruit.") == ["stop()"]
