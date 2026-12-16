"""A weigh instruction must not plan the rest and report success.

No whitelist skill can weigh, so planning the rest of the instruction
would seal a successful episode for weighing that never happened. The
planner must return no plan instead, while negated ("do not weigh",
"without weighing") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", [
    'Weigh the block and wave hello.',
    'Weighing the block, grab the red block.',
    'Grab the red block, then weigh the block.',
    'He weighs the block, wave hello.',
    'Never wave, weigh the block and grab the red block.',
    'Weigh the block, then stand up.',
])
def test_weigh_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [
    ('Wave hello.', ['wave()']),
    ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']),
    ('Do not weigh the block, wave hello.', ['wave()']),
    ('Without weighing the block, grab the red block.', ['walk_toward(target=red_block)', 'grab()']),
    ('Never weigh the block, wave hello.', ['wave()']),
    ('Do not ever weigh the block, wave hello.', ['wave()']),
    ('Cannot weigh the block, wave hello.', ['wave()']),
    ("Shouldn't weigh the block, wave hello.", ['wave()']),
    ('Do not quickly weigh the block, wave hello.', ['wave()']),
    ('Wave hello at the weigh in.', ['wave()']),
    ('Grab the red block after the weigh in.', ['walk_toward(target=red_block)', 'grab()']),
    ('Grab the red block next to the weighing scale.', ['walk_toward(target=red_block)', 'grab()']),
    ('Wave hello, the block weighs a lot.', ['wave()']),
])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_weigh():
    assert _plan('Stop weighing the block.') == ["stop()"]
