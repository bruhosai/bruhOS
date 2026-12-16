"""A water instruction must not plan the rest and report success.

No whitelist skill can water, so planning the rest of the instruction
would seal a successful episode for watering that never happened. The
planner must return no plan instead, while negated ("do not water",
"without watering") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Water the plant and wave hello.', 'Watering the plant, grab the red block.', 'Grab the red block, then water the plant.', 'He waters the plant, wave hello.', 'Never wave, water the plant and grab the red block.', 'Water the plant, then stand up.'])
def test_water_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not water the plant, wave hello.', ['wave()']), ('Without watering the plant, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never water the plant, wave hello.', ['wave()']), ('Do not ever water the plant, wave hello.', ['wave()']), ('Cannot water the plant, wave hello.', ['wave()']), ("Shouldn't water the plant, wave hello.", ['wave()']), ('Do not quickly water the plant, wave hello.', ['wave()']), ('Grab the red block next to the water.', ['walk_toward(target=red_block)', 'grab()']), ('Grab my water bottle and wave hello.', ['wave()']), ('Do not jump or water the plant, grab the red block.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_water():
    assert _plan('Stop watering the plant.') == ["stop()"]
