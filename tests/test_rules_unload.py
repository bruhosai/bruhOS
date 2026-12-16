"""Unload instruction must not plan the rest and report success.

No whitelist skill can unload, so planning the rest of the instruction
would seal a successful episode for unloading that never happened. The
planner must return no plan instead, while negated ("do not unload",
"without unloading") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Unload the truck and wave hello.', 'Unloading the truck, grab the red block.', 'Grab the red block, then unload the truck.', 'He unloads the truck, wave hello.', 'Never wave, unload the truck and grab the red block.', 'Unload the truck, then stand up.'])
def test_unload_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not unload the truck, wave hello.', ['wave()']), ('Without unloading the truck, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never unload the truck, wave hello.', ['wave()']), ('Do not ever unload the truck, wave hello.', ['wave()']), ('Cannot unload the truck, wave hello.', ['wave()']), ("Shouldn't unload the truck, wave hello.", ['wave()']), ('Do not quickly unload the truck, wave hello.', ['wave()']), ('Grab the red block near the unload bin.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_unload():
    assert _plan('Stop unloading the truck.') == ["stop()"]
