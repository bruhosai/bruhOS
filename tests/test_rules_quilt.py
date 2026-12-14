"""Quilt instruction must not plan the rest and report success.

No whitelist skill can quilt, so planning the rest of the instruction
would seal a successful episode for quilting that never happened. The
planner must return no plan instead, while negated ("do not quilt",
"without quilting") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Quilt the blanket and wave hello.', 'Quilting the blanket, grab the red block.', 'Grab the red block, then quilt the blanket.', 'He quilts the blanket, wave hello.', 'Never wave, quilt the blanket and grab the red block.', 'Quilt the blanket, then stand up.', 'After you quilted the blanket, wave hello.'])
def test_quilt_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not quilt the blanket, wave hello.', ['wave()']), ('Without quilting the blanket, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never quilt the blanket, wave hello.', ['wave()']), ('Do not ever quilt the blanket, wave hello.', ['wave()']), ('Cannot quilt the blanket, wave hello.', ['wave()']), ("Shouldn't quilt the blanket, wave hello.", ['wave()']), ('Do not quickly quilt the blanket, wave hello.', ['wave()']), ('Grab the quilted red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the quilt.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_quilt():
    assert _plan("Stop quilting the blanket.") == ["stop()"]
