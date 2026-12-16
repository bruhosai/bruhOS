"""Glaze instruction must not plan the rest and report success.

No whitelist skill can glaze, so planning the rest of the instruction
would seal a successful episode for glazing that never happened. The
planner must return no plan instead, while negated ("do not glaze",
"without glazing") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Glaze the cake and wave hello.', 'Glazing the cake, grab the red block.', 'Grab the red block, then glaze the cake.', 'He glazes the cake, wave hello.', 'Never wave, glaze the cake and grab the red block.', 'Glaze the cake, then stand up.', 'After you glazed the cake, wave hello.'])
def test_glaze_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not glaze the cake, wave hello.', ['wave()']), ('Without glazing the cake, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never glaze the cake, wave hello.', ['wave()']), ('Do not ever glaze the cake, wave hello.', ['wave()']), ('Cannot glaze the cake, wave hello.', ['wave()']), ("Shouldn't glaze the cake, wave hello.", ['wave()']), ('Do not quickly glaze the cake, wave hello.', ['wave()']), ('Grab the glaze red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the glazed red block.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_glaze():
    assert _plan("Stop glazing the cake.") == ["stop()"]
