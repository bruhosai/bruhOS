"""A measure instruction must not plan the rest and report success.

No whitelist skill can measure, so planning the rest of the instruction
would seal a successful episode for measuring that never happened. The
planner must return no plan instead, while negated ("do not measure",
"without measuring") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", [
    'Measure the block and wave hello.',
    'Measuring the block, grab the red block.',
    'Grab the red block, then measure the block.',
    'He measures the block, wave hello.',
    'Never wave, measure the block and grab the red block.',
    'Measure the block, then stand up.',
])
def test_measure_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [
    ('Wave hello.', ['wave()']),
    ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']),
    ('Do not measure the block, wave hello.', ['wave()']),
    ('Without measuring the block, grab the red block.', ['walk_toward(target=red_block)', 'grab()']),
    ('Never measure the block, wave hello.', ['wave()']),
    ('Do not ever measure the block, wave hello.', ['wave()']),
    ('Cannot measure the block, wave hello.', ['wave()']),
    ("Shouldn't measure the block, wave hello.", ['wave()']),
    ('Do not quickly measure the block, wave hello.', ['wave()']),
    ('Grab the red block next to the tape measure.', ['walk_toward(target=red_block)', 'grab()']),
    ('Wave hello next to the measuring tape.', ['wave()']),
    ('Grab the red block next to the measured line.', ['walk_toward(target=red_block)', 'grab()']),
    ('Wave hello, safety measures matter.', ['wave()']),
])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_measure():
    assert _plan('Stop measuring the block.') == ["stop()"]
