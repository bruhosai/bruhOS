"""Sail instruction must not plan the rest and report success.

No whitelist skill can sail, so planning the rest of the instruction
would seal a successful episode for sailing that never happened. The
planner must return no plan instead, while negated ("do not sail",
"without sailing") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Sail the boat and wave hello.', 'Sailing the boat, grab the red block.', 'Grab the red block, then sail the boat.', 'He sails the boat, wave hello.', 'Never wave, sail the boat and grab the red block.', 'Sail the boat, then stand up.'])
def test_sail_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not sail the boat, wave hello.', ['wave()']), ('Without sailing the boat, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never sail the boat, wave hello.', ['wave()']), ('Do not ever sail the boat, wave hello.', ['wave()']), ('Cannot sail the boat, wave hello.', ['wave()']), ("Shouldn't sail the boat, wave hello.", ['wave()']), ('Do not quickly sail the boat, wave hello.', ['wave()']), ('Grab the red block near the sail.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_sail():
    assert _plan('Stop sailing the boat.') == ["stop()"]
