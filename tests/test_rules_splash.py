"""Splash instruction must not plan the rest and report success.

No whitelist skill can splash, so planning the rest of the instruction
would seal a successful episode for splashing that never happened. The
planner must return no plan instead, while negated ("do not splash",
"without splashing") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Splash the water and wave hello.', 'Splashing the water, grab the red block.', 'Grab the red block, then splash the water.', 'He splashes the water, wave hello.', 'Never wave, splash the water and grab the red block.', 'Splash the water, then stand up.'])
def test_splash_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not splash the water, wave hello.', ['wave()']), ('Without splashing the water, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never splash the water, wave hello.', ['wave()']), ('Do not ever splash the water, wave hello.', ['wave()']), ('Cannot splash the water, wave hello.', ['wave()']), ("Shouldn't splash the water, wave hello.", ['wave()']), ('Do not quickly splash the water, wave hello.', ['wave()']), ('Grab the red block near the splash bin.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_splash():
    assert _plan('Stop splashing the water.') == ["stop()"]
