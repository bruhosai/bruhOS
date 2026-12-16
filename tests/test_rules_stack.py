"""A stack instruction must not plan the rest and report success.

No whitelist skill can stack, so planning the rest of the instruction
would seal a successful episode for stacking that never happened. The
planner must return no plan instead, while negated ("do not stack",
"without stacking") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", [
    'Stack the blocks and wave hello.',
    'Stacking the blocks, grab the red block.',
    'Grab the red block, then stack the blocks.',
    'He stacks the blocks, wave hello.',
    'Never wave, stack the blocks and grab the red block.',
    'Stack the blocks, then stand up.',
])
def test_stack_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [
    ('Wave hello.', ['wave()']),
    ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']),
    ('Do not stack the blocks, wave hello.', ['wave()']),
    ('Without stacking the blocks, grab the red block.', ['walk_toward(target=red_block)', 'grab()']),
    ('Never stack the blocks, wave hello.', ['wave()']),
    ('Do not ever stack the blocks, wave hello.', ['wave()']),
    ('Cannot stack the blocks, wave hello.', ['wave()']),
    ("Shouldn't stack the blocks, wave hello.", ['wave()']),
    ('Do not quickly stack the blocks, wave hello.', ['wave()']),
    ('Grab the red block next to a stack of books.', ['walk_toward(target=red_block)', 'grab()']),
    ('Wave hello next to the stack of books.', ['wave()']),
    ('Wave hello near book stack.', ['wave()']),
])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_stack():
    assert _plan('Stop stacking the blocks.') == ["stop()"]
