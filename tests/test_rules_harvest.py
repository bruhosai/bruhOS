"""Harvest instruction must not plan the rest and report success.

No whitelist skill can harvest, so planning the rest of the instruction
would seal a successful episode for harvesting that never happened. The
planner must return no plan instead, while negated ("do not harvest",
"without harvesting") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Harvest the crop and wave hello.', 'Harvesting the crop, grab the red block.', 'Grab the red block, then harvest the crop.', 'He harvests the crop, wave hello.', 'Never wave, harvest the crop and grab the red block.', 'Harvest the crop, then stand up.'])
def test_harvest_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not harvest the crop, wave hello.', ['wave()']), ('Without harvesting the crop, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never harvest the crop, wave hello.', ['wave()']), ('Do not ever harvest the crop, wave hello.', ['wave()']), ('Cannot harvest the crop, wave hello.', ['wave()']), ("Shouldn't harvest the crop, wave hello.", ['wave()']), ('Do not quickly harvest the crop, wave hello.', ['wave()']), ('Grab the red block near the harvest.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the wheat harvest red block.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_harvest():
    assert _plan('Stop harvesting the crop.') == ["stop()"]
