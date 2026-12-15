"""Flange instruction must not plan the rest and report success.

No whitelist skill can flange, so planning the rest of the instruction
would seal a successful episode for flanging that never happened. The
planner must return no plan instead, while negated ("do not flange",
"without flanging") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Flange the pipe and wave hello.', 'Flanging the pipe, grab the red block.', 'Grab the red block, then flange the pipe.', 'He flanges the pipe, wave hello.', 'Never wave, flange the pipe and grab the red block.', 'Flange the pipe, then stand up.', 'After you flanged the pipe, wave hello.'])
def test_flange_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not flange the pipe, wave hello.', ['wave()']), ('Without flanging the pipe, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never flange the pipe, wave hello.', ['wave()']), ('Do not ever flange the pipe, wave hello.', ['wave()']), ('Cannot flange the pipe, wave hello.', ['wave()']), ("Shouldn't flange the pipe, wave hello.", ['wave()']), ('Do not quickly flange the pipe, wave hello.', ['wave()']), ('Grab the flanged red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the flanged pipe.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_flange():
    assert _plan("Stop flanging the pipe.") == ["stop()"]
