"""Darken instruction must not plan the rest and report success.

No whitelist skill can darken, so planning the rest of the instruction
would seal a successful episode for darkening that never happened. The
planner must return no plan instead, while negated ("do not darken",
"without darkening") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Darken the room and wave hello.', 'Darkening the room, grab the red block.', 'Grab the red block, then darken the room.', 'He darkens the room, wave hello.', 'Never wave, darken the room and grab the red block.', 'Darken the room, then stand up.'])
def test_darken_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not darken the room, wave hello.', ['wave()']), ('Without darkening the room, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never darken the room, wave hello.', ['wave()']), ('Do not ever darken the room, wave hello.', ['wave()']), ('Cannot darken the room, wave hello.', ['wave()']), ("Shouldn't darken the room, wave hello.", ['wave()']), ('Do not quickly darken the room, wave hello.', ['wave()']), ('Grab the red block near the darken bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly darkened red block.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_darken():
    assert _plan('Stop darkening the room.') == ["stop()"]
