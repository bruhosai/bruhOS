"""A snap instruction must not plan the rest and report success.

No whitelist skill snaps, so "Snap your fingers and wave hello."
planning [wave] would seal a successful episode for snapping that
never happened. The planner must return no plan instead, while
negated ("do not snap", "without snapping") uses plan exactly as
before, and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", [
    "Snap your fingers and wave hello.",
    "Snapping, grab the red block.",
    "Put the red block in the box, then snap.",
    "He snaps, wave hello.",
    "Give a snap and wave hello.",
    "Never wave, snap and grab the red block.",
    "Snap, then stand up.",
    "Snap and kick the ball.",
    "Snapping, follow the line.",
    "Snap and put the red block in the box.",
])
def test_snap_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [
    ("Wave hello.", ["wave()"]),
    ("Grab the red block.", ["walk_toward(target=red_block)", "grab()"]),
    ("Do not snap, wave hello.", ["wave()"]),
    ("Without snapping, grab the red block.", ["walk_toward(target=red_block)", "grab()"]),
    ("Never snap, wave hello.", ["wave()"]),
    ("Do not ever snap, wave hello.", ["wave()"]),
    ("Take a snapshot and wave hello.", ["wave()"]),
])
def test_plain_and_negated_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_snap():
    assert _plan("Stop snapping.") == ["stop()"]
