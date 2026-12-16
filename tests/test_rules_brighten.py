"""Brighten instruction must not plan the rest and report success.

No whitelist skill can brighten, so planning the rest of the instruction
would seal a successful episode for brightening that never happened. The
planner must return no plan instead, while negated ("do not brighten",
"without brightening") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Brighten the room and wave hello.', 'Brightening the room, grab the red block.', 'Grab the red block, then brighten the room.', 'He brightens the room, wave hello.', 'Never wave, brighten the room and grab the red block.', 'Brighten the room, then stand up.'])
def test_brighten_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not brighten the room, wave hello.', ['wave()']), ('Without brightening the room, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never brighten the room, wave hello.', ['wave()']), ('Do not ever brighten the room, wave hello.', ['wave()']), ('Cannot brighten the room, wave hello.', ['wave()']), ("Shouldn't brighten the room, wave hello.", ['wave()']), ('Do not quickly brighten the room, wave hello.', ['wave()']), ('Grab the red block near the brighten bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly brightened red block.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_brighten():
    assert _plan('Stop brightening the room.') == ["stop()"]
