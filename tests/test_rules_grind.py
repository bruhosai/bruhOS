"""Grind instruction must not plan the rest and report success.

No whitelist skill can grind, so planning the rest of the instruction
would seal a successful episode for grinding that never happened. The
planner must return no plan instead, while negated ("do not grind",
"without grinding") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Grind the coffee and wave hello.', 'Grinding the coffee, grab the red block.', 'Grab the red block, then grind the coffee.', 'He grinds the coffee, wave hello.', 'Never wave, grind the coffee and grab the red block.', 'Grind the coffee, then stand up.', 'After you ground the coffee, wave hello.'])
def test_grind_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grind the coffee, wave hello.', ['wave()']), ('Without grinding the coffee, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never grind the coffee, wave hello.', ['wave()']), ('Do not ever grind the coffee, wave hello.', ['wave()']), ('Cannot grind the coffee, wave hello.', ['wave()']), ("Shouldn't grind the coffee, wave hello.", ['wave()']), ('Do not quickly grind the coffee, wave hello.', ['wave()']), ('Grab the grind red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the ground red block.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_grind():
    assert _plan("Stop grinding the coffee.") == ["stop()"]
