"""A poke instruction must not plan the rest and report success.

No whitelist skill pokes, so "Poke the red block and wave hello."
planning [wave] would seal a successful episode for poking that
never happened. The planner must return no plan instead, while
negated ("do not poke", "without poking") uses plan exactly as
before, and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", [
    "Poke the red block and wave hello.",
    "Poking the box, grab the red block.",
    "Put the red block in the box, then poke it.",
    "He pokes the box, wave hello.",
    "Give the red block a poke and wave hello.",
    "Never wave, poke the box and grab the red block.",
    "Poke the box, then stand up.",
    "Poke the red block and kick the ball.",
    "Poking the red block, follow the line.",
    "Poke the box and put the red block in the box.",
])
def test_poke_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [
    ("Wave hello.", ["wave()"]),
    ("Grab the red block.", ["walk_toward(target=red_block)", "grab()"]),
    ("Do not poke the red block, wave hello.", ["wave()"]),
    ("Without poking the box, grab the red block.",
     ["walk_toward(target=red_block)", "grab()"]),
    ("Never poke the box, wave hello.", ["wave()"]),
    ("Do not ever poke the box, wave hello.", ["wave()"]),
    ("Put the red block in the box.",
     ["detect(target=red_block)", "walk_toward(target=red_block)", "grab()",
      "walk_toward(target=box)", "release()"]),
])
def test_plain_and_negated_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_poke():
    assert _plan("Stop poking.") == ["stop()"]
