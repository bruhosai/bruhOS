"""Braid instruction must not plan the rest and report success.

No whitelist skill can braid, so planning the rest of the instruction
would seal a successful episode for braiding that never happened. The
planner must return no plan instead, while negated ("do not braid",
"without braiding") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Braid the rope and wave hello.', 'Braiding the rope, grab the red block.', 'Grab the red block, then braid the rope.', 'He braids the rope, wave hello.', 'Never wave, braid the rope and grab the red block.', 'Braid the rope, then stand up.'])
def test_braid_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not braid the rope, wave hello.', ['wave()']), ('Without braiding the rope, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never braid the rope, wave hello.', ['wave()']), ('Do not ever braid the rope, wave hello.', ['wave()']), ('Cannot braid the rope, wave hello.', ['wave()']), ("Shouldn't braid the rope, wave hello.", ['wave()']), ('Do not quickly braid the rope, wave hello.', ['wave()']), ('Grab the braid red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the french braid red block.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_braid():
    assert _plan('Stop braiding the rope.') == ["stop()"]
