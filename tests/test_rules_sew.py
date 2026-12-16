"""A sew instruction must not plan the rest and report success.

No whitelist skill can sew, so planning the rest of the instruction
would seal a successful episode for sewing that never happened. The
planner must return no plan instead, while negated ("do not sew",
"without sewing") uses plan exactly as before, and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", [
    'Sew the shirt and wave hello.',
    'Sewing the shirt, grab the red block.',
    'Put the red block in the box, then sew the shirt.',
    'He sews the shirt, wave hello.',
    'Never wave, sew the shirt and grab the red block.',
    'Sew the shirt, then stand up.',
])
def test_sew_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [
    ('Wave hello.', ['wave()']),
    ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']),
    ('Do not sew the shirt, wave hello.', ['wave()']),
    ('Without sewing the shirt, grab the red block.', ['walk_toward(target=red_block)', 'grab()']),
    ('Never sew the shirt, wave hello.', ['wave()']),
    ('Do not ever sew the shirt, wave hello.', ['wave()']),
    ('Cannot sew the shirt, wave hello.', ['wave()']),
    ('Grab the red block next to the sewing machine.', ['walk_toward(target=red_block)', 'grab()']),
    ('Grab the red block next to the sewing kit.', ['walk_toward(target=red_block)', 'grab()']),
    ('Grab the red block next to the sewing.', ['walk_toward(target=red_block)', 'grab()']),
])
def test_plain_and_negated_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_sew():
    assert _plan("Stop sewing the shirt.") == ["stop()"]
