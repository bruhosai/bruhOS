"""Garnish instruction must not plan the rest and report success.

No whitelist skill can garnish, so planning the rest of the instruction
would seal a successful episode for garnishing that never happened. The
planner must return no plan instead, while negated ("do not garnish",
"without garnishing") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Garnish the dish and wave hello.', 'Garnishing the dish, grab the red block.', 'Grab the red block, then garnish the dish.', 'He garnishes the dish, wave hello.', 'Never wave, garnish the dish and grab the red block.', 'Garnish the dish, then stand up.', 'After you garnished the dish, wave hello.'])
def test_garnish_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not garnish the dish, wave hello.', ['wave()']), ('Without garnishing the dish, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never garnish the dish, wave hello.', ['wave()']), ('Do not ever garnish the dish, wave hello.', ['wave()']), ('Cannot garnish the dish, wave hello.', ['wave()']), ("Shouldn't garnish the dish, wave hello.", ['wave()']), ('Do not quickly garnish the dish, wave hello.', ['wave()']), ('Grab the garnish red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the garnished red block.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_garnish():
    assert _plan("Stop garnishing the dish.") == ["stop()"]
