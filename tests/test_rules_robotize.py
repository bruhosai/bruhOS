"""Robotize instruction must not plan the rest and report success.

No whitelist skill can robotize, so planning the rest of the instruction
would seal a successful episode for robotizing that never happened. The
planner must return no plan instead, while negated ("do not robotize",
"without robotizing") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Robotize the warehouse and wave hello.', 'Robotizing the warehouse, grab the red block.', 'Grab the red block, then robotize the warehouse.', 'He robotizes the warehouse, wave hello.', 'Never wave, robotize the warehouse and grab the red block.', 'Robotize the warehouse, then stand up.', 'After you robotized the warehouse, wave hello.'])
def test_robotize_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not robotize the warehouse, wave hello.', ['wave()']), ('Without robotizing the warehouse, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never robotize the warehouse, wave hello.', ['wave()']), ('Do not ever robotize the warehouse, wave hello.', ['wave()']), ('Cannot robotize the warehouse, wave hello.', ['wave()']), ("Shouldn't robotize the warehouse, wave hello.", ['wave()']), ('Do not quickly robotize the warehouse, wave hello.', ['wave()']), ('Grab the robotized red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the robotize.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_robotize():
    assert _plan("Stop robotizing the warehouse.") == ["stop()"]
