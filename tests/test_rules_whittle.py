"""Whittle instruction must not plan the rest and report success.

No whitelist skill can whittle, so planning the rest of the instruction
would seal a successful episode for whittling that never happened. The
planner must return no plan instead, while negated ("do not whittle",
"without whittling") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Whittle the wood and wave hello.', 'Whittleing the wood, grab the red block.', 'Grab the red block, then whittle the wood.', 'He whittles the wood, wave hello.', 'Never wave, whittle the wood and grab the red block.', 'Whittle the wood, then stand up.', 'After you whittled the wood, wave hello.'])
def test_whittle_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not whittle the wood, wave hello.', ['wave()']), ('Without whittling the wood, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never whittle the wood, wave hello.', ['wave()']), ('Do not ever whittle the wood, wave hello.', ['wave()']), ('Cannot whittle the wood, wave hello.', ['wave()']), ("Shouldn't whittle the wood, wave hello.", ['wave()']), ('Do not quickly whittle the wood, wave hello.', ['wave()']), ('Grab the whittled red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the whittle.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_whittle():
    assert _plan("Stop whittling the wood.") == ["stop()"]
