"""Dehumidify instruction must not plan the rest and report success.

No whitelist skill can dehumidify, so planning the rest of the instruction
would seal a successful episode for dehumidifying that never happened. The
planner must return no plan instead, while negated ("do not dehumidify",
"without dehumidifying") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Dehumidify the room and wave hello.', 'Dehumidifying the room, grab the red block.', 'Grab the red block, then dehumidify the room.', 'He dehumidifies the room, wave hello.', 'Never wave, dehumidify the room and grab the red block.', 'Dehumidify the room, then stand up.', 'After you dehumidified the room, wave hello.'])
def test_dehumidify_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not dehumidify the room, wave hello.', ['wave()']), ('Without dehumidifying the room, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never dehumidify the room, wave hello.', ['wave()']), ('Do not ever dehumidify the room, wave hello.', ['wave()']), ('Cannot dehumidify the room, wave hello.', ['wave()']), ("Shouldn't dehumidify the room, wave hello.", ['wave()']), ('Do not quickly dehumidify the room, wave hello.', ['wave()']), ('Grab the dehumidified red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the dehumidify.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_dehumidify():
    assert _plan("Stop dehumidifying the room.") == ["stop()"]
