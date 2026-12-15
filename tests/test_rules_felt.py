"""Felt instruction must not plan the rest and report success.

No whitelist skill can felt, so planning the rest of the instruction
would seal a successful episode for felting that never happened. The
planner must return no plan instead, while negated ("do not felt",
"without felting") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Felt the wool and wave hello.', 'Felting the wool, grab the red block.', 'Grab the red block, then felt the wool.', 'He felts the wool, wave hello.', 'Never wave, felt the wool and grab the red block.', 'Felt the wool, then stand up.', 'After you felted the wool, wave hello.'])
def test_felt_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not felt the wool, wave hello.', ['wave()']), ('Without felting the wool, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never felt the wool, wave hello.', ['wave()']), ('Do not ever felt the wool, wave hello.', ['wave()']), ('Cannot felt the wool, wave hello.', ['wave()']), ("Shouldn't felt the wool, wave hello.", ['wave()']), ('Do not quickly felt the wool, wave hello.', ['wave()']), ('Grab the felted red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the felted wool.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_felt():
    assert _plan("Stop felting the wool.") == ["stop()"]
