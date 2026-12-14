"""Sprout instruction must not plan the rest and report success.

No whitelist skill can sprout, so planning the rest of the instruction
would seal a successful episode for sprouting that never happened. The
planner must return no plan instead, while negated ("do not sprout",
"without sprouting") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Sprout the beans and wave hello.', 'Sprouting the beans, grab the red block.', 'Grab the red block, then sprout the beans.', 'He sprouts the beans, wave hello.', 'Never wave, sprout the beans and grab the red block.', 'Sprout the beans, then stand up.', 'After you sprouted the beans, wave hello.'])
def test_sprout_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not sprout the beans, wave hello.', ['wave()']), ('Without sprouting the beans, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never sprout the beans, wave hello.', ['wave()']), ('Do not ever sprout the beans, wave hello.', ['wave()']), ('Cannot sprout the beans, wave hello.', ['wave()']), ("Shouldn't sprout the beans, wave hello.", ['wave()']), ('Do not quickly sprout the beans, wave hello.', ['wave()']), ('Grab the sprout red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the sprouted red block.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_sprout():
    assert _plan("Stop sprouting the beans.") == ["stop()"]
