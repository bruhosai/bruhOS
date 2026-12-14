"""A stir instruction must not plan the rest and report success.

No whitelist skill can stir (a pot, soup, or a drink), so "Stir the
pot and wave hello." planning the rest would seal a successful
episode for stirring that never happened. The planner must return
no plan instead, while negated ("do not stir", "without stirring")
uses plan exactly as before, and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", [
    "Stir the pot and wave hello.",
    "Stirring the soup, grab the red block.",
    "Put the red block in the box, then stir the soup.",
    "She stirs, wave hello.",
    "Stir it and wave hello.",
    "Never wave, stir and grab the red block.",
    "Stir, then stand up.",
    "Stir and kick the ball.",
    "Stirring the soup, follow the line.",
    "After you stirred the soup, wave hello.",
])
def test_stir_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [
    ("Wave hello.", ["wave()"]),
    ("Grab the red block.", ["walk_toward(target=red_block)", "grab()"]),
    ("Do not stir, wave hello.", ["wave()"]),
    ("Without stirring, grab the red block.", ["walk_toward(target=red_block)", "grab()"]),
    ("Never stir, wave hello.", ["wave()"]),
    ("Do not ever stir, wave hello.", ["wave()"]),
    ("Wave at the stirrup.", ["wave()"]),
])
def test_plain_and_negated_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_stir():
    assert _plan("Stop stirring.") == ["stop()"]
