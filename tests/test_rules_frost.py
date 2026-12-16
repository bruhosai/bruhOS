"""Frost instruction must not plan the rest and report success.

No whitelist skill can frost, so planning the rest of the instruction
would seal a successful episode for frosting that never happened. The
planner must return no plan instead, while negated ("do not frost",
"without frosting") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Frost the cake and wave hello.', 'Frosting the cake, grab the red block.', 'Grab the red block, then frost the cake.', 'He frosts the cake, wave hello.', 'Never wave, frost the cake and grab the red block.', 'Frost the cake, then stand up.', 'Grab the red block, frosting the cake, wave hello.'])
def test_frost_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not frost the cake, wave hello.', ['wave()']), ('Without frosting the cake, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never frost the cake, wave hello.', ['wave()']), ('Do not ever frost the cake, wave hello.', ['wave()']), ('Cannot frost the cake, wave hello.', ['wave()']), ("Shouldn't frost the cake, wave hello.", ['wave()']), ('Do not quickly frost the cake, wave hello.', ['wave()']), ('Grab frosting and wave hello.', ['wave()']), ('Take some frosting and wave hello.', ['wave()']), ('Grab the red block near the frost bin.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_frost():
    assert _plan('Stop frosting the cake.') == ["stop()"]
