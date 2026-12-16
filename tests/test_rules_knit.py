"""A knit instruction must not plan the rest and report success.

No whitelist skill can knit, so planning the rest of the instruction
would seal a successful episode for knitting that never happened. The
planner must return no plan instead, while negated ("do not knit",
"without knitting") uses plan exactly as before, and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", [
    'Knit a scarf and wave hello.',
    'Knitting a scarf, grab the red block.',
    'Put the red block in the box, then knit a scarf.',
    'He knits a scarf, wave hello.',
    'Never wave, knit a scarf and grab the red block.',
    'Knit a scarf, then stand up.',
    'Do the knitting and wave hello.',
])
def test_knit_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [
    ('Wave hello.', ['wave()']),
    ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']),
    ('Do not knit a scarf, wave hello.', ['wave()']),
    ('Without knitting a scarf, grab the red block.', ['walk_toward(target=red_block)', 'grab()']),
    ('Never knit a scarf, wave hello.', ['wave()']),
    ('Do not ever knit a scarf, wave hello.', ['wave()']),
    ('Cannot knit a scarf, wave hello.', ['wave()']),
    ('Grab the red block next to the knitting.', ['walk_toward(target=red_block)', 'grab()']),
])
def test_plain_and_negated_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_knit():
    assert _plan("Stop knitting a scarf.") == ["stop()"]
