"""Plant instruction must not plan the rest and report success.

No whitelist skill can plant, so planning the rest of the instruction
would seal a successful episode for planting that never happened. The
planner must return no plan instead, while negated ("do not plant",
"without planting") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Plant the seeds and wave hello.', 'Planting the seeds, grab the red block.', 'Grab the red block, then plant the seeds.', 'He plants the seeds, wave hello.', 'Never wave, plant the seeds and grab the red block.', 'Plant the seeds, then stand up.'])
def test_plant_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not plant the seeds, wave hello.', ['wave()']), ('Without planting the seeds, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never plant the seeds, wave hello.', ['wave()']), ('Do not ever plant the seeds, wave hello.', ['wave()']), ('Cannot plant the seeds, wave hello.', ['wave()']), ("Shouldn't plant the seeds, wave hello.", ['wave()']), ('Do not quickly plant the seeds, wave hello.', ['wave()']), ('Grab the plant red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the house plant red block.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_plant():
    assert _plan('Stop planting the seeds.') == ["stop()"]
