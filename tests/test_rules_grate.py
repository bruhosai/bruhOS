"""A grate instruction must not plan the rest and report success.

No whitelist skill can grate (cheese, carrots, or ginger), so "Grate
the cheese and wave hello." planning the rest would seal a successful
episode for grating that never happened. The planner must return
no plan instead, while negated ("do not grate", "without grating")
uses plan exactly as before, and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", [
    "Grate the cheese and wave hello.",
    "Grating the carrots, grab the red block.",
    "Put the red block in the box, then grate the cheese.",
    "She grates, wave hello.",
    "Grate it and wave hello.",
    "Never wave, grate and grab the red block.",
    "Grate, then stand up.",
    "Grate and kick the ball.",
    "Grating the ginger, follow the line.",
    "After you grated the cheese, wave hello.",
])
def test_grate_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [
    ("Wave hello.", ["wave()"]),
    ("Grab the red block.", ["walk_toward(target=red_block)", "grab()"]),
    ("Do not grate, wave hello.", ["wave()"]),
    ("Without grating, grab the red block.", ["walk_toward(target=red_block)", "grab()"]),
    ("Never grate, wave hello.", ["wave()"]),
    ("Do not ever grate, wave hello.", ["wave()"]),
    ("Wave, I am grateful.", ["wave()"]),
])
def test_plain_and_negated_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_grate():
    assert _plan("Stop grating.") == ["stop()"]
