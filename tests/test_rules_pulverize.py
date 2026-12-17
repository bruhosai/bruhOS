"""Pulverize instruction must not plan the rest and report success.

No whitelist skill can pulverize, so planning the rest of the instruction
would seal a successful episode for pulverizing that never happened. The
planner must return no plan instead, while negated ("do not pulverize",
"without pulverizing") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Pulverize the rock and wave hello.', 'Pulverizeing the rock, grab the red block.', 'Grab the red block, then pulverize the rock.', 'He pulverizes the rock, wave hello.', 'Never wave, pulverize the rock and grab the red block.', 'Pulverize the rock, then stand up.', 'After you pulverized the rock, wave hello.'])
def test_pulverize_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not pulverize the rock, wave hello.', ['wave()']), ('Without pulverizing the rock, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never pulverize the rock, wave hello.', ['wave()']), ('Do not ever pulverize the rock, wave hello.', ['wave()']), ('Cannot pulverize the rock, wave hello.', ['wave()']), ("Shouldn't pulverize the rock, wave hello.", ['wave()']), ('Do not quickly pulverize the rock, wave hello.', ['wave()']), ('Grab the pulverized red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the pulverize.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_pulverize():
    assert _plan("Stop pulverizing the rock.") == ["stop()"]
