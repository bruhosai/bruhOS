"""Devour instruction must not plan the rest and report success.

No whitelist skill can devour, so planning the rest of the instruction
would seal a successful episode for devouring that never happened. The
planner must return no plan instead, while negated ("do not devour",
"without devouring") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Devour the sandwich and wave hello.', 'Devouring the sandwich, grab the red block.', 'Grab the red block, then devour the sandwich.', 'He devours the sandwich, wave hello.', 'Never wave, devour the sandwich and grab the red block.', 'Devour the sandwich, then stand up.'])
def test_devour_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not devour the sandwich, wave hello.', ['wave()']), ('Without devouring the sandwich, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never devour the sandwich, wave hello.', ['wave()']), ('Do not ever devour the sandwich, wave hello.', ['wave()']), ('Cannot devour the sandwich, wave hello.', ['wave()']), ("Shouldn't devour the sandwich, wave hello.", ['wave()']), ('Do not quickly devour the sandwich, wave hello.', ['wave()']), ('Grab the red block near the devour bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly devoured red block.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_devour():
    assert _plan('Stop devouring the sandwich.') == ["stop()"]
