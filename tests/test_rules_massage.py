"""A massage instruction must not plan the rest and report success.

No whitelist skill can massage, so planning the rest of the instruction
would seal a successful episode for massaging that never happened. The
planner must return no plan instead, while negated ("do not massage",
"without massaging") uses plan exactly as before, and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", [
    'Massage my shoulders and wave hello.',
    'Massaging my shoulders, grab the red block.',
    'Put the red block in the box, then massage my shoulders.',
    'He massages my shoulders, wave hello.',
    'Never wave, massage my shoulders and grab the red block.',
    'Massage my shoulders, then stand up.',
    'Give my shoulders a massage and wave hello.',
    'Give me a massage and wave hello.',
])
def test_massage_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [
    ('Wave hello.', ['wave()']),
    ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']),
    ('Do not massage my shoulders, wave hello.', ['wave()']),
    ('Without massaging my shoulders, grab the red block.', ['walk_toward(target=red_block)', 'grab()']),
    ('Never massage my shoulders, wave hello.', ['wave()']),
    ('Do not ever massage my shoulders, wave hello.', ['wave()']),
    ('Cannot massage my shoulders, wave hello.', ['wave()']),
    ('Wave hello after a massage.', ['wave()']),
])
def test_plain_and_negated_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_massage():
    assert _plan("Stop massaging my shoulders.") == ["stop()"]
