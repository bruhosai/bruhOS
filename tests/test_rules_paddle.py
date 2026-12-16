"""Paddle instruction must not plan the rest and report success.

No whitelist skill can paddle, so planning the rest of the instruction
would seal a successful episode for paddling that never happened. The
planner must return no plan instead, while negated ("do not paddle",
"without paddling") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Paddle the canoe and wave hello.', 'Paddling the canoe, grab the red block.', 'Grab the red block, then paddle the canoe.', 'He paddles the canoe, wave hello.', 'Never wave, paddle the canoe and grab the red block.', 'Paddle the canoe, then stand up.'])
def test_paddle_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not paddle the canoe, wave hello.', ['wave()']), ('Without paddling the canoe, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never paddle the canoe, wave hello.', ['wave()']), ('Do not ever paddle the canoe, wave hello.', ['wave()']), ('Cannot paddle the canoe, wave hello.', ['wave()']), ("Shouldn't paddle the canoe, wave hello.", ['wave()']), ('Do not quickly paddle the canoe, wave hello.', ['wave()']), ('Grab the red block near the paddle.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_paddle():
    assert _plan('Stop paddling the canoe.') == ["stop()"]
