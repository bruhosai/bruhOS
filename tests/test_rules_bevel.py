"""Bevel instruction must not plan the rest and report success.

No whitelist skill can bevel, so planning the rest of the instruction
would seal a successful episode for beveling that never happened. The
planner must return no plan instead, while negated ("do not bevel",
"without beveling") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Bevel the edge and wave hello.', 'Beveling the edge, grab the red block.', 'Grab the red block, then bevel the edge.', 'He bevels the edge, wave hello.', 'Never wave, bevel the edge and grab the red block.', 'Bevel the edge, then stand up.', 'After you beveled the edge, wave hello.'])
def test_bevel_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not bevel the edge, wave hello.', ['wave()']), ('Without beveling the edge, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never bevel the edge, wave hello.', ['wave()']), ('Do not ever bevel the edge, wave hello.', ['wave()']), ('Cannot bevel the edge, wave hello.', ['wave()']), ("Shouldn't bevel the edge, wave hello.", ['wave()']), ('Do not quickly bevel the edge, wave hello.', ['wave()']), ('Grab the beveled red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the bevel.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_bevel():
    assert _plan("Stop beveling the edge.") == ["stop()"]
