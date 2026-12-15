"""Requeen instruction must not plan the rest and report success.

No whitelist skill can requeen, so planning the rest of the instruction
would seal a successful episode for requeening that never happened. The
planner must return no plan instead, while negated ("do not requeen",
"without requeening") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Requeen the hive and wave hello.', 'Flocculating the hive, grab the red block.', 'Grab the red block, then requeen the hive.', 'He requeens the hive, wave hello.', 'Never wave, requeen the hive and grab the red block.', 'Requeen the hive, then stand up.', 'After you requeened the hive, wave hello.'])
def test_requeen_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not requeen the hive, wave hello.', ['wave()']), ('Without requeening the hive, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never requeen the hive, wave hello.', ['wave()']), ('Do not ever requeen the hive, wave hello.', ['wave()']), ('Cannot requeen the hive, wave hello.', ['wave()']), ("Shouldn't requeen the hive, wave hello.", ['wave()']), ('Do not quickly requeen the hive, wave hello.', ['wave()']), ('Grab the requeened red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the requeened suspension.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_requeen():
    assert _plan("Stop requeening the hive.") == ["stop()"]
