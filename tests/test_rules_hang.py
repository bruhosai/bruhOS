"""Hang instruction must not plan the rest and report success.

No whitelist skill can hang, so planning the rest of the instruction
would seal a successful episode for hanging that never happened. The
planner must return no plan instead, while negated ("do not hang",
"without hanging") uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Hang the picture and wave hello.', 'Hanging the picture, grab the red block.', 'Grab the red block, then hang the picture.', 'He hangs the picture, wave hello.', 'Never wave, hang the picture and grab the red block.', 'Hang the picture, then stand up.'])
def test_hang_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not hang the picture, wave hello.', ['wave()']), ('Without hanging the picture, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never hang the picture, wave hello.', ['wave()']), ('Do not ever hang the picture, wave hello.', ['wave()']), ('Cannot hang the picture, wave hello.', ['wave()']), ("Shouldn't hang the picture, wave hello.", ['wave()']), ('Do not quickly hang the picture, wave hello.', ['wave()']), ('Grab the hanging red block.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_hang():
    assert _plan('Stop hanging the picture.') == ["stop()"]
