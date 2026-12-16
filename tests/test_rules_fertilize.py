"""Fertilize instruction must not plan the rest and report success.

No whitelist skill can fertilize, so planning the rest of the instruction
would seal a successful episode for fertilizing that never happened. The
planner must return no plan instead, while negated ("do not fertilize",
"without fertilizing") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Fertilize the plant and wave hello.', 'Fertilizing the plant, grab the red block.', 'Grab the red block, then fertilize the plant.', 'He fertilizes the plant, wave hello.', 'Never wave, fertilize the plant and grab the red block.', 'Fertilize the plant, then stand up.', 'Grab the fertilizing red block.', 'Grab the fertilising red block.'])
def test_fertilize_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not fertilize the plant, wave hello.', ['wave()']), ('Without fertilizing the plant, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never fertilize the plant, wave hello.', ['wave()']), ('Do not ever fertilize the plant, wave hello.', ['wave()']), ('Cannot fertilize the plant, wave hello.', ['wave()']), ("Shouldn't fertilize the plant, wave hello.", ['wave()']), ('Do not quickly fertilize the plant, wave hello.', ['wave()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_fertilize():
    assert _plan('Stop fertilizing the plant.') == ["stop()"]
