"""Swing instruction must not plan the rest and report success.

No whitelist skill can swing, so planning the rest of the instruction
would seal a successful episode for swing that never happened. The
planner must return no plan instead, while negated ("do not swing",
"without swing") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Swing the bat and wave hello.', 'Swing the bat, grab the red block.', 'Grab the red block, then swing the bat.', 'He swings the bat, wave hello.', 'Never wave, swing the bat and grab the red block.', 'Swing the bat, then stand up.'])
def test_swing_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not swing the bat, wave hello.', ['wave()']), ('Without swing the bat, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never swing the bat, wave hello.', ['wave()']), ('Do not ever swing the bat, wave hello.', ['wave()']), ('Cannot swing the bat, wave hello.', ['wave()']), ("Shouldn't swing the bat, wave hello.", ['wave()']), ('Do not quickly swing the bat, wave hello.', ['wave()']), ('Grab the red block near the swing.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_swing():
    assert _plan('Stop swing the bat.') == ["stop()"]
