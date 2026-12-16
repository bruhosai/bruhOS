"""Lap instruction must not plan the rest and report success.

No whitelist skill can lap, so planning the rest of the instruction
would seal a successful episode for lapping that never happened. The
planner must return no plan instead, while negated ("do not lap",
"without lapping") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Lap the surface and wave hello.', 'Lapping the surface, grab the red block.', 'Grab the red block, then lap the surface.', 'He laps the surface, wave hello.', 'Never wave, lap the surface and grab the red block.', 'Lap the surface, then stand up.', 'After you lapped the surface, wave hello.'])
def test_lap_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not lap the surface, wave hello.', ['wave()']), ('Without lapping the surface, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never lap the surface, wave hello.', ['wave()']), ('Do not ever lap the surface, wave hello.', ['wave()']), ('Cannot lap the surface, wave hello.', ['wave()']), ("Shouldn't lap the surface, wave hello.", ['wave()']), ('Do not quickly lap the surface, wave hello.', ['wave()']), ('Grab the lapped red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the lap.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_lap():
    assert _plan("Stop lapping the surface.") == ["stop()"]
