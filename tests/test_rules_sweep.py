"""A sweep instruction must not plan the rest and report success.

No whitelist skill can sweep, so planning the rest of the instruction
would seal a successful episode for sweeping that never happened. The
planner must return no plan instead, while negated ("do not sweep",
"without sweeping") uses plan exactly as before, and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Sweep the floor and wave hello.', 'Sweeping the floor, grab the red block.', 'Put the red block in the box, then sweep the floor.', 'He sweeps the floor, wave hello.', 'Never wave, sweep the floor and grab the red block.', 'Sweep the floor, then stand up.'])
def test_sweep_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [
    ("Wave hello.", ["wave()"]),
    ("Grab the red block.", ["walk_toward(target=red_block)", "grab()"]),
    ("Do not sweep the floor, wave hello.", ["wave()"]),
    ("Without sweeping the floor, grab the red block.", ["walk_toward(target=red_block)", "grab()"]),
    ("Never sweep the floor, wave hello.", ["wave()"]),
    ("Do not ever sweep the floor, wave hello.", ["wave()"]),
    ("Cannot sweep the floor, wave hello.", ["wave()"]),
    ("Wave at the sweeping robot.", ["wave()"]),
])
def test_plain_and_negated_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_sweep():
    assert _plan("Stop sweeping the floor.") == ["stop()"]
