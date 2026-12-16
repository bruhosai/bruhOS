"""Carve instruction must not plan the rest and report success.

No whitelist skill can carve, so planning the rest of the instruction
would seal a successful episode for carving that never happened. The
planner must return no plan instead, while negated ("do not carve",
"without carving") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Carve the wood and wave hello.', 'Carving the wood, grab the red block.', 'Grab the red block, then carve the wood.', 'He carves the wood, wave hello.', 'Never wave, carve the wood and grab the red block.', 'Carve the wood, then stand up.'])
def test_carve_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not carve the wood, wave hello.', ['wave()']), ('Without carving the wood, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never carve the wood, wave hello.', ['wave()']), ('Do not ever carve the wood, wave hello.', ['wave()']), ('Cannot carve the wood, wave hello.', ['wave()']), ("Shouldn't carve the wood, wave hello.", ['wave()']), ('Do not quickly carve the wood, wave hello.', ['wave()']), ('Grab the hand carved red block.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_carve():
    assert _plan('Stop carving the wood.') == ["stop()"]
